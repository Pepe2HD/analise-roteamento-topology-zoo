# Análise de Algoritmos de Caminhos Mínimos em Topologias Reais de Redes

Repositório desenvolvido como parte prática de um artigo científico para a disciplina de **Teoria dos Grafos**, focado na análise comparativa de algoritmos clássicos de roteamento (**BFS**, **Dijkstra** e **A\***) aplicados a topologias reais de redes de computadores extraídas do repositório **Internet Topology Zoo**.

---

## Sobre o Projeto e o Artigo

O objetivo do estudo é investigar como o tamanho, a estrutura topológica (grafos simples vs. multigrafos) e a presença de atributos de custo (grafos ponderados vs. não-ponderados) influenciam o desempenho do roteamento em redes de computadores modeladas como grafos \(G = (V, E)\).

Para garantir uma avaliação imparcial (*all-pairs*), cada algoritmo calcula a rota entre **todos os pares únicos possíveis** de roteadores \(\frac{\vert{}V\vert{}(\vert{}V\vert{}-1)}{2}\) em 10 redes reais selecionadas, avaliando três métricas principais:
1. **Tempo Médio de Execução (ms)**
2. **Número Médio de Saltos (Hops)**
3. **Custo Médio da Rota** (calculado via métrica OSPF \(\frac{10^9}{\text{banda}}\) quando há velocidade do enlace, ou distância física em km via fórmula de Haversine quando há geolocalização completa).

---

## Estrutura do Repositório

```text
analise-roteamento-topology-zoo/
├── datasets/                          # Topologias (.graphml) baixadas do Internet Topology Zoo
├── resultados/                        # Saídas geradas automaticamente pelos scripts
│   ├── resultados_completos_artigo.csv
│   ├── graficos_ponderados.png
│   └── graficos_nao_ponderados.png
├── 01_extracao_e_roteamento.py        # Script principal: download, classificação e execução dos algoritmos
├── 02_geracao_graficos.py             # Script secundário: leitura do CSV e geração dos gráficos comparativos
└── README.md                          # Documentação do projeto
```

---

## Topologias Selecionadas (10 Redes)

As redes foram divididas em dois grupos equilibrados para contrastar o comportamento dos algoritmos com e sem pesos nas arestas:

* **Grupo 1 — Grafos Ponderados (5 redes):** `Abilene` (11 nós), `Nsfnet` (13 nós), `Goodnet` (17 nós), `AttMpls` (25 nós — *Multigrafo*) e `Rnp` (31 nós).
* **Grupo 2 — Grafos Não-Ponderados (5 redes):** `Geant2012` (40 nós), `Sinet` (74 nós), `GtsCe` (149 nós), `UsCarrier` (158 nós) e `Cogentco` (197 nós — *Multigrafo*).

---

## Como Executar o Projeto

### Pré-requisitos
Certifique-se de ter o **Python 3.8+** instalado. Instale as bibliotecas necessárias executando:

```bash
pip install networkx requests pandas matplotlib seaborn
```

### Passo a Passo
1. **Clone este repositório:**
   ```bash
   git clone https://github.com
   cd analise-roteamento-topology-zoo
   ```

2. **Execute a extração e os experimentos de roteamento:**
   ```bash
   python 01_extracao_e_roteamento.py
   ```
   > *Nota: O script cria automaticamente as pastas `datasets/` e `resultados/`, baixa os arquivos `.graphml` oficiais (caso não estejam locais), classifica cada grafo e salva a tabela consolidada em `resultados/resultados_completos_artigo.csv`.*

3. **Gere os gráficos comparativos para o artigo:**
   ```bash
   python 02_geracao_graficos.py
   ```
   > *Nota: Este script lê o CSV gerado no passo anterior e salva as figuras em alta resolução (`300 DPI`) dentro da pasta `resultados/`.*

*(Alternativamente, ambos os scripts podem ser executados diretamente em células sequenciais no **Google Colab**).*

---

## Resumo dos Resultados Obtidos

* **Menor Número de Saltos vs. Menor Custo (Grafos Ponderados):** O **BFS** apresentou consistentemente a menor média de saltos em todas as topologias, porém gerou rotas significativamente mais caras (ex.: na rede *Goodnet*, o BFS obteve custo médio de `3204.98 km` contra `2413.20 km` do Dijkstra e A\*). Isso evidencia que minimizar saltos não garante eficiência de custo em redes heterogêneas.
* **Otimalidade e Eficiência da Heurística (Dijkstra vs. A\*):** Nos grafos ponderados, o **Dijkstra** e o **A\*** encontraram exatamente os mesmos custos ótimos e saltos médios, validando a admissibilidade da heurística geográfica. Em redes densas e maiores (como *AttMpls* e *Rnp*), o A\* reduziu o tempo de busca em relação ao Dijkstra ao direcionar a exploração rumo ao destino.
* **Desempenho em Grafos Não-Ponderados:** Quando todas as arestas possuem custo unitário, os três algoritmos empatam no número médio de saltos. Contudo, o **BFS** mostrou-se de **3,5x a 7,8x mais rápido** que o Dijkstra e o A\* (ex.: `0.01059 ms` contra `0.07423 ms` na rede *Sinet*), demonstrando que o uso de filas de prioridade gera sobrecarga desnecessária em topologias sem pesos.

---

## Referência da Base de Dados

As topologias utilizadas foram obtidas do repositório de preservação de longo prazo do **Internet Topology Zoo**:
> Knight, S., Nguyen, H. X., Falkner, N., Bowden, R., & Roughan, M. (2011). *The Internet Topology Zoo*. IEEE Journal on Selected Areas in Communications, 29(9), 1765-1775.
