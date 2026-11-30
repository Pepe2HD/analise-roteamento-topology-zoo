import networkx as nx
import requests
import time
import math
import os
import pandas as pd

# ==============================================================================
# 1. CONFIGURAÇÃO DE PASTAS E DOWNLOAD AUTOMÁTICO
# ==============================================================================
pasta_dados = "datasets"       # Nome da pasta onde os arquivos .graphml ficarão
pasta_saida = "resultados"     # Nome da pasta onde o CSV final será salvo

# Cria as pastas automaticamente se elas ainda não existirem
os.makedirs(pasta_dados, exist_ok=True)
os.makedirs(pasta_saida, exist_ok=True)

arquivos_redes = [
    # --- Grupo 1: 5 Redes Ponderadas ---
    "Abilene.graphml",
    "Nsfnet.graphml",
    "Goodnet.graphml",
    "AttMpls.graphml",
    "Rnp.graphml",
    
    # --- Grupo 2: 5 Redes Não-Ponderadas ---
    "Geant2012.graphml",
    "Sinet.graphml",
    "GtsCe.graphml",
    "UsCarrier.graphml",
    "Cogentco.graphml"
]

base_url = "https://githubusercontent.com"

# Verifica se cada arquivo já existe na pasta 'datasets/'; se não existir, baixa
for rede in arquivos_redes:
    caminho_completo = os.path.join(pasta_dados, rede)
    if not os.path.exists(caminho_completo):
        r = requests.get(base_url + rede)
        if r.status_code == 200:
            with open(caminho_completo, "wb") as f:
                f.write(r.content)
        else:
            print(f"❌ Erro ao baixar {rede}")

# ==============================================================================
# 2. FUNÇÕES AUXILIARES (Pesos Estritos, Heurística A* e Carregamento)
# ==============================================================================
def haversine(lat1, lon1, lat2, lon2):
    """Calcula a distância em km entre duas coordenadas geográficas."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

def carregar_e_preparar_grafo(caminho):
    """Lê GraphML/GML e exige metadados completos para classificar como Ponderado."""
    if caminho.endswith(".graphml"):
        G_raw = nx.read_graphml(caminho)
    elif caminho.endswith(".gml"):
        G_raw = nx.read_gml(caminho, label="id")
    else:
        raise ValueError("Formato não suportado. Use .graphml ou .gml")

    G = nx.Graph(G_raw)

    # Garante que o grafo seja conexo
    if not nx.is_connected(G):
        maior_comp = max(nx.connected_components(G), key=len)
        G = G.subgraph(maior_comp).copy()

    # Verifica se 100% das arestas têm 'weight' ou 'LinkSpeedRaw', ou se 100% dos nós têm coordenadas
    todas_tem_weight = all('weight' in d for _, _, d in G.edges(data=True))
    todas_tem_banda = all('LinkSpeedRaw' in d and float(d['LinkSpeedRaw']) > 0 for _, _, d in G.edges(data=True))
    todos_tem_coord = all('Latitude' in G.nodes[n] and 'Longitude' in G.nodes[n] for n in G.nodes())

    tem_peso = False

    if todas_tem_weight:
        tem_peso = True
        for u, v, d in G.edges(data=True):
            d['custo'] = float(d['weight'])
    elif todas_tem_banda:
        tem_peso = True
        for u, v, d in G.edges(data=True):
            d['custo'] = 1e9 / float(d['LinkSpeedRaw'])
    elif todos_tem_coord:
        tem_peso = True
        for u, v, d in G.edges(data=True):
            dist = haversine(
                float(G.nodes[u]['Latitude']), float(G.nodes[u]['Longitude']),
                float(G.nodes[v]['Latitude']), float(G.nodes[v]['Longitude'])
            )
            d['custo'] = dist if dist > 0 else 1.0
    else:
        tem_peso = False
        for u, v, d in G.edges(data=True):
            d['custo'] = 1.0

    return G, G_raw, tem_peso, todos_tem_coord

def heuristica_astar(G, tem_coordenadas):
    """Retorna a heurística geográfica se todos os nós tiverem coordenadas; senão, 0."""
    if not tem_coordenadas:
        return lambda u, v: 0.0

    def h(u, v):
        return haversine(
            float(G.nodes[u]['Latitude']), float(G.nodes[u]['Longitude']),
            float(G.nodes[v]['Latitude']), float(G.nodes[v]['Longitude'])
        )
    return h

# ==============================================================================
# 3. EXECUÇÃO DOS ALGORITMOS (BFS, Dijkstra e A*)
# ==============================================================================
resultados_gerais = []

for arquivo in arquivos_redes:
    caminho_arquivo = os.path.join(pasta_dados, arquivo)
    
    if not os.path.exists(caminho_arquivo):
        print(f"⚠️ Arquivo '{caminho_arquivo}' não encontrado. Pulando...")
        continue

    G, G_raw, tem_peso, tem_coord = carregar_e_preparar_grafo(caminho_arquivo)
    nos = list(G.nodes())
    pares = [(nos[i], nos[j]) for i in range(len(nos)) for j in range(i + 1, len(nos))]
    total_pares = len(pares)

    tipo_grafo = [
        "Direcionado" if G_raw.is_directed() else "Não-Direcionado",
        "Multigrafo" if G_raw.is_multigraph() else "Simples",
        "Ponderado" if tem_peso else "Não-Ponderado"
    ]
    descricao_tipo = " | ".join(tipo_grafo)

    # --- BFS ---
    tempos_bfs, saltos_bfs, custos_bfs = [], [], []
    for origem, destino in pares:
        t0 = time.perf_counter()
        caminho = nx.shortest_path(G, source=origem, target=destino, weight=None)
        t1 = time.perf_counter()
        tempos_bfs.append((t1 - t0) * 1000)
        saltos_bfs.append(len(caminho) - 1)
        if tem_peso:
            custos_bfs.append(sum(G[caminho[k]][caminho[k+1]]['custo'] for k in range(len(caminho)-1)))

    # --- DIJKSTRA ---
    tempos_dij, saltos_dij, custos_dij = [], [], []
    for origem, destino in pares:
        t0 = time.perf_counter()
        caminho = nx.dijkstra_path(G, source=origem, target=destino, weight='custo')
        t1 = time.perf_counter()
        tempos_dij.append((t1 - t0) * 1000)
        saltos_dij.append(len(caminho) - 1)
        if tem_peso:
            custos_dij.append(sum(G[caminho[k]][caminho[k+1]]['custo'] for k in range(len(caminho)-1)))

    # --- A* ---
    h_func = heuristica_astar(G, tem_coord)
    tempos_astar, saltos_astar, custos_astar = [], [], []
    for origem, destino in pares:
        t0 = time.perf_counter()
        caminho = nx.astar_path(G, source=origem, target=destino, heuristic=h_func, weight='custo')
        t1 = time.perf_counter()
        tempos_astar.append((t1 - t0) * 1000)
        saltos_astar.append(len(caminho) - 1)
        if tem_peso:
            custos_astar.append(sum(G[caminho[k]][caminho[k+1]]['custo'] for k in range(len(caminho)-1)))

    metricas = [
        ("BFS", tempos_bfs, saltos_bfs, custos_bfs),
        ("Dijkstra", tempos_dij, saltos_dij, custos_dij),
        ("A*", tempos_astar, saltos_astar, custos_astar)
    ]

    for nome_alg, t_lista, s_lista, c_lista in metricas:
        resultados_gerais.append({
            "Rede": arquivo,
            "Categoria": "Ponderado" if tem_peso else "Não-Ponderado",
            "Nós (|V|)": G.number_of_nodes(),
            "Arestas (|E|)": G.number_of_edges(),
            "Tipo Original": descricao_tipo,
            "Algoritmo": nome_alg,
            "Tempo Médio (ms)": round(sum(t_lista) / total_pares, 5),
            "Saltos Médios": round(sum(s_lista) / total_pares, 2),
            "Custo Médio": round(sum(c_lista) / total_pares, 2) if tem_peso else "N/A"
        })

# ==============================================================================
# 4. EXIBIÇÃO E EXPORTAÇÃO NA PASTA 'resultados/'
# ==============================================================================
df_resultados = pd.DataFrame(resultados_gerais)
display(df_resultados)

caminho_csv = os.path.join(pasta_saida, "resultados_completos_artigo.csv")
df_resultados.to_csv(caminho_csv, index=False)
print(f"\n✅ Tabela salva em '{caminho_csv}'!")
