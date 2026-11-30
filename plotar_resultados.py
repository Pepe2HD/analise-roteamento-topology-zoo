import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configura e cria a pasta de resultados automaticamente se não existir
pasta_saida = "resultados"
os.makedirs(pasta_saida, exist_ok=True)

caminho_csv = os.path.join(pasta_saida, "resultados_completos_artigo.csv")

# Verifica se o CSV já foi gerado pelo primeiro script antes de tentar ler
if not os.path.exists(caminho_csv):
    raise FileNotFoundError(
        f"O arquivo '{caminho_csv}' não foi encontrado. "
        "Execute primeiro o script '01_extracao_e_roteamento.py' para gerar os dados."
    )

df = pd.read_csv(caminho_csv)
df["Rede"] = df["Rede"].str.replace(".graphml", "", regex=False)
sns.set_theme(style="whitegrid")

# ==============================================================================
# IMAGEM 1: REDES PONDERADAS (Tempo, Saltos e Custo)
# ==============================================================================
df_pond = df[df["Categoria"] == "Ponderado"].copy()
df_pond["Custo Médio"] = pd.to_numeric(df_pond["Custo Médio"])

fig1, axes1 = plt.subplots(1, 3, figsize=(18, 5))
fig1.suptitle("Desempenho dos Algoritmos em Grafos Ponderados (5 Redes)", fontsize=14, fontweight="bold")

sns.barplot(data=df_pond, x="Rede", y="Tempo Médio (ms)", hue="Algoritmo", ax=axes1, palette="viridis")
axes1.set_title("Tempo Médio de Execução (ms)")
axes1.tick_params(axis='x', rotation=25)

sns.barplot(data=df_pond, x="Rede", y="Saltos Médios", hue="Algoritmo", ax=axes1, palette="viridis")
axes1.set_title("Número Médio de Saltos")
axes1.tick_params(axis='x', rotation=25)

sns.barplot(data=df_pond, x="Rede", y="Custo Médio", hue="Algoritmo", ax=axes1, palette="viridis")
axes1.set_yscale("log")
axes1.set_title("Custo Médio da Rota (Escala Log)")
axes1.tick_params(axis='x', rotation=25)

plt.tight_layout()
caminho_img1 = os.path.join(pasta_saida, "graficos_ponderados.png")
plt.savefig(caminho_img1, dpi=300, bbox_inches="tight")
plt.show()

# ==============================================================================
# IMAGEM 2: REDES NÃO-PONDERADAS (Tempo e Saltos)
# ==============================================================================
df_npond = df[df["Categoria"] == "Não-Ponderado"].copy()

fig2, axes2 = plt.subplots(1, 2, figsize=(13, 5))
fig2.suptitle("Desempenho dos Algoritmos em Grafos Não-Ponderados (5 Redes)", fontsize=14, fontweight="bold")

sns.barplot(data=df_npond, x="Rede", y="Tempo Médio (ms)", hue="Algoritmo", ax=axes2, palette="magma")
axes2.set_title("Tempo Médio de Execução (ms)")
axes2.tick_params(axis='x', rotation=25)

sns.barplot(data=df_npond, x="Rede", y="Saltos Médios", hue="Algoritmo", ax=axes2, palette="magma")
axes2.set_title("Número Médio de Saltos (Idêntico entre algoritmos)")
axes2.tick_params(axis='x', rotation=25)

plt.tight_layout()
caminho_img2 = os.path.join(pasta_saida, "graficos_nao_ponderados.png")
plt.savefig(caminho_img2, dpi=300, bbox_inches="tight")
plt.show()

print(f"✅ Imagens salvas com sucesso em '{caminho_img1}' e '{caminho_img2}'!")
