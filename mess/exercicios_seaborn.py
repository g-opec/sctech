"""Aula: Visualização com Seaborn com a base da Zé Pequeno

Banco: zepequeno_dw.sqlite (modelo estrela da Zé Pequeno)

Na semana passada usamos gráficos para INVESTIGAR os dados (AED). Agora o foco
é COMUNICAR: escolher o gráfico certo, deixar claro o que ele mostra e
entregar a figura pronta para um relatório.

    Pergunta -> Dados -> Tipo de gráfico -> Ajustes -> Interpretação

    1. Gráfico certo  -> sns.lineplot(), sns.barplot(), sns.scatterplot(), sns.heatmap()
    2. Contexto       -> título com a mensagem, rótulos com unidade, anotações
    3. Estilo         -> sns.set_theme(), paletas, sns.set_context()
    4. Layout         -> plt.subplots(), sns.FacetGrid(), sns.pairplot()
    5. Exportação     -> fig.savefig("arquivo.png", dpi=300, bbox_inches="tight")

Os exemplos dos slides (com os datasets do Seaborn) estão em outro arquivo:
exercicios_seaborn_datasets.py. A numeração é a mesma: o exercício 1 de lá e o
exercício 1 daqui tratam do mesmo assunto.

Tabelas usadas:
    vw_vendas_completas  -> 1 linha = 1 venda (716 vendas)
    dim_tempo            -> calendário com os 60 meses (2022 a 2026)
    vw_meta_x_realizado  -> meta e realizado por regional e mês (177 linhas)

Como fazer: escreva o código onde está "# Seu código aqui" e responda às
perguntas nas linhas "# Resposta:". Os valores em "Confira" servem para você
saber se acertou. Os exemplos resolvidos já desenham o gráfico.

Bibliotecas:
    pip install pandas matplotlib seaborn
"""
from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Troque pelo caminho do banco no seu computador
caminho_banco = Path("/home/leonardo/leoteste/cursopython/Zepequeno/zepequeno_dw.sqlite")

if not caminho_banco.exists():
    raise FileNotFoundError(f"Banco não encontrado: {caminho_banco}")

conexao = sqlite3.connect(caminho_banco)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.float_format", "{:,.2f}".format)

# Vendas: 1 linha = 1 lançamento de venda da planilha
df = pd.read_sql_query("SELECT * FROM vw_vendas_completas", conexao)

# Faturamento mês a mês com o calendário completo (60 meses, 0 nos meses vazios).
# É a mesma tabela que montamos no exercício 3 da AED.
mensal = pd.read_sql_query("SELECT tempo_id, ano, mes, nome_mes FROM dim_tempo", conexao)
faturamento = df.groupby("tempo_id")["valor_venda"].sum()
mensal["faturamento"] = mensal["tempo_id"].map(faturamento).fillna(0)
mensal["periodo"] = pd.to_datetime(mensal["tempo_id"].astype(str), format="%Y%m")

# Metas: 1 linha = 1 regional em 1 mês (só Joinville, Blumenau e Florianópolis)
metas = pd.read_sql_query("SELECT * FROM vw_meta_x_realizado", conexao)
metas["ano"] = metas["tempo_id"] // 100

sns.set_theme(style="whitegrid")

pasta_graficos = Path(__file__).parent / "graficos_seaborn" / "datasets"
pasta_graficos.mkdir(parents=True, exist_ok=True)

def mostrar_grafico(nome_arquivo):
    """Salva o gráfico atual em graficos_seaborn/datasets e exibe na tela."""
    plt.tight_layout()
    plt.savefig(pasta_graficos / nome_arquivo, dpi=110, bbox_inches="tight")
    plt.show()
    plt.close("all")

# #####################################################################
# AULA 1 — GRÁFICOS BÁSICOS: LINHA, BARRA E DISPERSÃO
# #####################################################################

# =====================================================================
# EXERCÍCIO 1 — Gráfico de linha: tendência no tempo
# Pergunta: a Zé Pequeno está vendendo mais ao longo dos anos?
# =====================================================================
'''
# 1a) Valor da venda por ano (exemplo resolvido)
plt.figure(figsize=(9, 4))
sns.lineplot(data=df, x="ano", y="valor_venda", marker="o")
plt.title("Valor da venda por ano")
plt.xlabel("Ano")
plt.ylabel("Valor da venda (R$)")
plt.xticks(range(2022, 2027))
plt.tight_layout()
plt.show()
# Resposta: cada ano tem de 97 a 195 vendas. O que o ponto de cada ano
#           representa: a soma ou a média? E a faixa sombreada?

#    Refaça mostrando o FATURAMENTO TOTAL de cada ano, sem a faixa sombreada.
#    Dica: estimator="sum" e errorbar=None
#    Confira: 2022 221.780,50 | 2024 405.457,00 (maior) | 2026 196.500,57
plt.figure(figsize=(9, 4))
sns.lineplot(data=df, x="ano", y="valor_venda", estimator="sum", errorbar=None, marker="o")
plt.title("Valor da venda por ano")
plt.xlabel("Ano")
plt.ylabel("Faturamento Total (R$)")
plt.xticks(range(2022, 2027))
plt.tight_layout()
mostrar_grafico("faturamento_total.png")

# Resposta: os dois gráficos contam a mesma história? A queda de 2026 é real?

# 1b) Mês a mês: rode o jeito ERRADO (exemplo resolvido)
plt.figure(figsize=(11, 4))
sns.lineplot(data=df, x="tempo_id", y="valor_venda")
plt.title("ERRADO: tempo_id como número e média por venda")
plt.tight_layout()
plt.show()
# Resposta: aponte 3 problemas deste gráfico.
#   Dica: o que acontece entre 202212 e 202301 no eixo x? O lineplot está
#   somando ou fazendo média? Os meses sem venda aparecem?

# 1c) Agora faça certo: use a tabela "mensal" (x="periodo", y="faturamento"),
#    com marker="o", título e rótulos.
#    Confira: 60 meses; maior mês 202306 com R$ 55.522,00; 12 meses com zero.
plt.figure(figsize=(11, 4))
sns.lineplot(data=mensal, x="periodo", y="faturamento", marker="o")
plt.title("Faturamento mensal")
plt.xlabel("Mês")
plt.ylabel("Faturamento (R$)")
plt.tight_layout()
plt.show()


# 1d) Faça uma linha por ano: tabela mensal, x="mes", y="faturamento", hue="ano",
#    palette="deep". Dica: plt.xticks(range(1, 13)) mostra os 12 meses.
plt.figure(figsize=(11, 4))
sns.lineplot(data=mensal, x="mes", y="faturamento", hue="ano", palette="deep" )
plt.xticks(range(1, 13))
plt.title(" Faturamento Ano")
plt.xlabel("Periodo")
plt.ylabel("Faturamento (R$)")
plt.tight_layout()
mostrar_grafico("linha_por_ano.png")

# Resposta: os anos têm o mesmo "patamar"? O que acontece em 2023 e 2026?

# =====================================================================
# EXERCÍCIO 2 — Gráfico de barra: comparar categorias
# Pergunta: qual produto, canal e regional vende mais?
# =====================================================================

# 2a) Faça um barplot do valor_venda por produto, com título e rótulos.
#    Confira: Paçoca 1.987,59 | Rolhas 2.141,56
plt.figure(figsize=(11, 4))
sns.barplot(data=df, x="produto", y="valor_venda")
plt.title("Valor por regional")
plt.xlabel("Produto")
plt.ylabel("Valor da venda (R$)")
plt.tight_layout()
mostrar_grafico("produto_valor_venda.png")

# Resposta: qual produto tem a venda maior? A barra mostra a soma ou a média?
#           O que é o traço preto no topo de cada barra?

# 2b) Separe por canal com hue="canal" e tire o traço preto (errorbar=None).
#    Confira: Paçoca/E-commerce 1.944,25 | Rolhas/Loja Física 2.159,73
plt.figure(figsize=(9, 4))
sns.barplot(data=df, x="produto", y="valor_venda", hue="canal", errorbar=None)
plt.title("Valor da venda por produto e canal")
plt.xlabel("Produto")
plt.ylabel("Valor da venda (R$)")
plt.tight_layout()
plt.show()

# Resposta: em qual canal a venda é maior, nos dois produtos?

# 2c) Rode o barplot por regional abaixo (exemplo resolvido).
ordem_qtd = df["regional"].value_counts().index
plt.figure(figsize=(11, 4))
sns.barplot(data=df, x="regional", y="valor_venda", order=ordem_qtd, errorbar=None)
plt.xticks(rotation=45)
plt.title("Valor por regional")
plt.tight_layout()
plt.show()
mostrar_grafico("ex2c_regional_media.png")
media_reg = df.groupby("regional")["valor_venda"].mean().sort_values(ascending=False)
print(media_reg)
# Resposta: pelo gráfico, qual regional parece a "melhor"? Quantas vendas ela tem?

#    Refaça com estimator="sum", ordenando as barras pelo faturamento total.
#    Dica: total_reg = df.groupby("regional")["valor_venda"].sum().sort_values(ascending=False)
#          order=total_reg.index
#    Confira: Joinville 539.695,47 | Florianópolis 438.976,80 | Blumenau 427.186,80
total_reg = df.groupby("regional")["valor_venda"].sum().sort_values(ascending=False)
plt.figure(figsize=(11, 4))
sns.barplot(data=df, x="regional", y="valor_venda", order=total_reg.index, estimator="sum", errorbar=None)
plt.xticks(rotation=45)
plt.title("Faturamento Por Regional")
plt.xlabel("Regional")
plt.ylabel("Faturamento total (R$)")
mostrar_grafico("Faturameto_por_regional")
print(total_reg)

# Resposta: qual dos dois gráficos responde "onde a Zé Pequeno vende mais?"
#           O que o barplot calcula quando você não informa o estimator?

# 2d) Faturamento por produto (x) e canal (hue), com estimator="sum" e errorbar=None.
#    Confira: Rolhas/Loja Física 388.750,90 (maior) | Paçoca/E-commerce 338.299,37 (menor)

plt.figure(figsize=(9, 4))
sns.barplot(data=df, x="produto", y="valor_venda", hue="canal", estimator="sum", errorbar=None)
plt.title("Faturamento por produto e canal")
plt.xlabel("Produto")
plt.ylabel("Faturamento (R$)")
plt.tight_layout()
plt.show()

# Resposta: algum canal domina? Onde está a maior diferença?


# =====================================================================
# EXERCÍCIO 3 — Gráfico de dispersão: relação entre duas variáveis
# Pergunta: quando uma variável aumenta, a outra muda junto?
# =====================================================================

# 3a) Dispersão da meta (x) e do realizado (y), usando a tabela metas.
#    Calcule a correlação e conte quantas linhas têm realizado igual a zero.
#    Dica: metas["meta"].corr(metas["realizado"])
#    Confira: correlação 0,02 | 39 linhas com zero
plt.figure(figsize=(7, 5))
sns.scatterplot(data=metas, x="meta", y="realizado")
plt.title("Meta x realizado por regional e mês")
plt.xlabel("Meta (R$)")
plt.ylabel("Realizado (R$)")
mostrar_grafico("ex3a_meta_realizado.png")
print(f"Correlação meta x realizado: {metas['meta'].corr(metas['realizado']):.2f}")  # 0,02
print("Linhas com realizado = 0:", (metas["realizado"] == 0).sum())                  # 39

# Resposta: o que é a fileira de pontos deitada lá embaixo? Uma correlação de
#           0,02 quer dizer que a meta não tem nada a ver com o realizado?

# 3b) Repita só com os meses que tiveram venda, com hue="regional".
#    Calcule a correlação geral e a de cada regional.
#    Dica: com_venda = metas[metas["realizado"] > 0]
#          for regional, grupo in com_venda.groupby("regional"): ...
#    Confira: 0,74 | Blumenau 0,83 | Florianópolis 0,74 | Joinville 0,62
com_venda = metas[metas["realizado"] > 0]
plt.figure(figsize=(7, 5))
sns.scatterplot(data=com_venda, x="meta", y="realizado", hue="regional", alpha=0.8)
plt.title("Meta x realizado (só meses com venda)")
plt.xlabel("Meta (R$)")
plt.ylabel("Realizado (R$)")
mostrar_grafico("ex3b_meta_realizado_sem_zeros.png")

print(f"Correlação sem os zeros: {com_venda['meta'].corr(com_venda['realizado']):.2f}")  # 0,74
for regional, grupo in com_venda.groupby("regional"):
    print(f"{regional}: {grupo['meta'].corr(grupo['realizado']):.2f}")


# Resposta: o que mudou na conclusão? O que isso ensina sobre dado faltante?
# Resposta: sem os zeros a correlação vai a 0,74: meta maior, realizado maior.
# Uma linha de filtro mudou a conclusão. Antes de calcular, olhe o gráfico.

# 3c) Dispersão de valor_venda (x) e comissao (y), com hue="canal".
#    Calcule a correlação total e a de cada canal, e o % médio da comissão
#    (comissao / valor_venda) em cada canal.
#    Confira: total 0,32 | cada canal 1,00 | E-commerce 12,0 % | Loja Física 3,5 %

plt.figure(figsize=(7, 5))
sns.scatterplot(data=df, x="valor_venda", y="comissao", hue="canal", alpha=0.6)
plt.title("Valor da venda x comissão")
plt.xlabel("Valor da venda (R$)")
plt.ylabel("Comissão (R$)")
mostrar_grafico("ex3c_valor_comissao.png")

print(f"Correlação total: {df['valor_venda'].corr(df['comissao']):.2f}")  # 0,32
for canal, grupo in df.groupby("canal"):
    pct = (grupo["comissao"] / grupo["valor_venda"]).mean() * 100
    print(f"{canal}: correlação {grupo['valor_venda'].corr(grupo['comissao']):.2f} | comissão {pct:.1f} %")


# Resposta: o que são as duas "retas"? Uma correlação de 0,32 quer dizer que a
#           comissão é "quase aleatória"?

# #####################################################################
# AULA 2 — CORRELAÇÃO, HEATMAPS E CUSTOMIZAÇÃO
# #####################################################################

# =====================================================================
# EXERCÍCIO 4 — Heatmap de correlação
# Pergunta: quais variáveis andam juntas?
# =====================================================================

# 4a) Rode a linha abaixo e veja o erro. Depois corrija com numeric_only=True e
#    faça o heatmap com annot=True, fmt=".2f" e cmap="viridis".
# df.corr() 
try:
    df.corr()
except ValueError as erro:
    print("df.corr() dá erro:", erro)  # could not convert string to float: 'Setembro'
corr_tudo = df.corr(numeric_only=True)
plt.figure(figsize=(8, 6))
sns.heatmap(corr_tudo, annot=True, fmt=".2f", cmap="viridis")
plt.title("Correlação de todas as colunas numéricas (viridis)")
mostrar_grafico("ex4a_heatmap_tudo.png")
print(corr_tudo)

# Resposta: por que o .corr() deu erro?
# Resposta: o heatmap mostra tempo_id x ano = 1,00 e venda_sk x ano = -0,43.
#           Essas correlações dizem algo sobre o negócio? Por quê?

#    Agora faça o heatmap só com valor_venda, comissao e margem_estimada,
#    usando cmap="coolwarm", center=0, vmin=-1, vmax=1.
#    Confira: valor x margem 0,87 | valor x comissão 0,32 | comissão x margem -0,16
colunas = ["valor_venda", "comissao", "margem_estimada"]
corr_vendas = df[colunas].corr()
plt.figure(figsize=(6, 5))
sns.heatmap(corr_vendas, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1)
plt.title("Correlação — vendas (coolwarm, center=0)")
mostrar_grafico("ex4a_heatmap_vendas.png")

# Resposta: em qual das duas paletas dá para ver que -0,16 é negativo?

# 4b) Metas: faça dois heatmaps lado a lado com meta, realizado e
#    atingimento_pct: um com todas as linhas e outro só com os meses com venda.
#    Dica: fig, axes = plt.subplots(1, 2, figsize=(13, 5)) e ax=axes[0] / ax=axes[1]
#          com_venda = metas[metas["realizado"] > 0]
#    Confira: meta x realizado 0,02 com zeros e 0,74 sem | 138 linhas sem zeros
com_venda = metas[metas["realizado"] > 0]
colunas_metas = ["meta", "realizado", "atingimento_pct"]
corr_com_zeros = metas[colunas_metas].corr()
corr_sem_zeros = com_venda[colunas_metas].corr()
print(corr_com_zeros)
print(corr_sem_zeros)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.heatmap(corr_com_zeros, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, ax=axes[0])
axes[0].set_title("Com os 39 zeros (177 linhas)")
sns.heatmap(corr_sem_zeros, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, ax=axes[1])
axes[1].set_title("Sem os zeros (138 linhas)")
mostrar_grafico("ex4b_heatmap_metas.png")

# Resposta: os 39 zeros são vendas reais? O que acontece com a matriz se você
#           não tratar o dado faltante antes de calcular?

# 4c) O heatmap só usa colunas numéricas. Crie a coluna ecommerce (1 ou 0) e
#    refaça o heatmap com valor_venda, comissao, margem_estimada e ecommerce.
#    Calcule também a margem média por canal.
#    Dica: df["ecommerce"] = (df["canal"] == "E-commerce").astype(int)
#    Confira: ecommerce x comissão 0,90 | ecommerce x margem -0,50
#             margem média: E-commerce 667,79 | Loja Física 866,60
df["ecommerce"] = (df["canal"] == "E-commerce").astype(int)
corr_canal = df[["valor_venda", "comissao", "margem_estimada", "ecommerce"]].corr()
print(corr_canal["ecommerce"])
print(df.groupby("canal")["margem_estimada"].mean())
plt.figure(figsize=(6, 5))
sns.heatmap(corr_canal, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1)
plt.title("Correlação com o canal como número (1 = E-commerce)")
mostrar_grafico("ex4c_heatmap_canal.png")


# Resposta: qual variável mais explica a comissão e a margem? Por que ela não
#           apareceu no heatmap do item a?

# 4d) Faça o heatmap de valor_venda, comissao e margem_estimada separado por
#    canal (dois heatmaps lado a lado).
#    Confira: valor x comissão 1,00 nos dois canais
colunas = ["valor_venda", "comissao", "margem_estimada"]
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for eixo, canal in zip(axes, ["E-commerce", "Loja Física"]):
    corr_um_canal = df[df["canal"] == canal][colunas].corr()
    sns.heatmap(corr_um_canal, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, ax=eixo)
    eixo.set_title(canal)
mostrar_grafico("ex4d_heatmap_por_canal.png")

# Resposta: compare com o 0,32 do item a. O que o heatmap do total esconde?

# =====================================================================
# EXERCÍCIO 5 — Heatmap além da correlação: tabelas coloridas
# Pergunta: dá para ver 5 anos de vendas numa figura só?
# =====================================================================

# 5a) Faturamento por ano (linhas) e mês (colunas), em R$ mil (exemplo resolvido).

tabela = df.pivot_table(index="ano", columns="mes", values="valor_venda", aggfunc="sum") / 1000
print(tabela)
plt.figure(figsize=(12, 4))
sns.heatmap(tabela, annot=True, fmt=".1f", cmap="flare", linewidths=0.5,
            cbar_kws={"label": "Faturamento (R$ mil)"})
plt.title("Faturamento por ano e mês (R$ mil)")
plt.xlabel("Mês")
plt.ylabel("Ano")
plt.tight_layout()
plt.show()

#    Confira: 12 células vazias | maior célula 55,5 (jun/2023)
# Resposta: o que são as células em branco? E os dois valores quase brancos
#           (1,5 e 2,3) no meio delas? Já vimos isso na AED?

# 5b) Faça o mesmo heatmap com a QUANTIDADE de vendas.
#    Dica: contagem = pd.crosstab(df["ano"], df["mes"])
#          sns.heatmap(..., annot=True, fmt="d", cmap="Blues")
contagem = pd.crosstab(df["ano"], df["mes"])
plt.figure(figsize=(12, 4))
sns.heatmap(contagem, annot=True, fmt="d", cmap="Blues", linewidths=0.5,
            cbar_kws={"label": "Quantidade de vendas"})
plt.title("Quantidade de vendas por ano e mês")
plt.xlabel("Mês")
plt.ylabel("Ano")
mostrar_grafico("ex5b_heatmap_contagem.png")


# Resposta: no crosstab os buracos viram 0; no pivot_table viram vazio.
#           "Zero" e "vazio" querem dizer a mesma coisa?

# 5c) Atingimento médio da meta por regional (linhas) e ano (colunas), só com
#    os meses com venda. Use uma paleta divergente centrada em 100.
#    Dica: atingimento = com_venda.pivot_table(index="regional", columns="ano",
#                                              values="atingimento_pct", aggfunc="mean")
#          sns.heatmap(atingimento, annot=True, fmt=".0f", cmap="vlag", center=100)
#          plt.yticks(rotation=0)
#    Confira: 2025 acima de 100 nas 3 regionais (Joinville 119,5) | Joinville 2026 85,6
com_venda = metas[metas["realizado"] > 0]
atingimento = com_venda.pivot_table(index="regional", columns="ano",
                                    values="atingimento_pct", aggfunc="mean")
print(atingimento)
plt.figure(figsize=(9, 3.5))
sns.heatmap(atingimento, annot=True, fmt=".0f", cmap="vlag", center=100, linewidths=0.5,
            cbar_kws={"label": "% da meta"})
plt.title("Atingimento médio da meta (%) — vermelho acima de 100 %, azul abaixo")
plt.xlabel("Ano")
plt.ylabel("")
plt.yticks(rotation=0)
mostrar_grafico("ex5c_heatmap_atingimento.png")

# Resposta: por que nos itens a e b a paleta é sequencial e aqui é divergente?
# Resposta: 2025 ficou todo vermelho. Foi um ano excelente? (lembre da AED)
'''
# =====================================================================
# EXERCÍCIO 6 — Customização: estilo, paleta, contexto e anotações
# Pergunta: o gráfico conta a história sozinho?
# =====================================================================

fat_ano = df.groupby("ano")["valor_venda"].sum().reset_index()
fat_ano["faturamento_mil"] = fat_ano["valor_venda"] / 1000
'''
# 6a) Barplot de faturamento_mil por ano (tabela fat_ano), com o tema
#    whitegrid, a paleta "flare", título e rótulos nos eixos.
#    Rode primeiro com palette="flare" sem hue e leia o aviso que aparece.
#    Depois corrija com hue="ano" e legend=False.
#    Confira: 2024 é o maior ano (405,46 mil)
sns.set_theme(style="whitegrid")
plt.figure(figsize=(7, 4))
sns.barplot(data=fat_ano, x="ano", y="faturamento_mil", hue="ano", palette="flare", legend=False)
plt.title("Faturamento por ano")
plt.xlabel("Ano")
plt.ylabel("Faturamento (R$ mil)")
mostrar_grafico("ex6a_tema_paleta.png")
print(fat_ano)

# Resposta: o que o aviso pede?

# 6b) Repita o gráfico do item a para cada contexto e compare.
#    Dica: for contexto in ["paper", "notebook", "talk", "poster"]:
#              sns.set_context(contexto) ...
#    No fim, volte ao padrão: sns.set_context("notebook")
for contexto in ["paper", "notebook", "talk", "poster"]:
    sns.set_context(contexto)
    plt.figure(figsize=(7, 4))
    sns.barplot(data=fat_ano, x="ano", y="faturamento_mil", hue="ano", palette="flare", legend=False)
    plt.title(f"Contexto: {contexto}")
    mostrar_grafico(f"ex6b_contexto_{contexto}.png")
sns.set_context("notebook")

# Resposta: o que muda de um contexto para o outro? Qual usar no projetor?

# 6c) "Antes e depois". Faturamento por mês nos anos completos (2022, 2024 e
#    2025). O ANTES já está pronto:

anos_completos = df[df["ano"].isin([2022, 2024, 2025])]
por_mes = anos_completos.groupby("mes")["valor_venda"].sum()
plt.figure(figsize=(9, 4))
sns.barplot(x=por_mes.index, y=por_mes.values)
plt.tight_layout()
plt.show()

#    Faça o DEPOIS, um gráfico que conte a história sozinho:
#      - título com a CONCLUSÃO (não só o assunto)
#      - eixo y em R$ mil, com a unidade no rótulo
#      - meses com nome (Jan, Fev, ...) no eixo x
#      - outubro em destaque e os outros meses em cinza
#      - uma linha tracejada na média: plt.axhline(...)
#      - uma anotação apontando para outubro: plt.annotate(...)
#    Dicas:
#      nomes = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
#      dados = pd.DataFrame({"mes": nomes, "faturamento_mil": por_mes.values / 1000})
#      cores = {nome: ("#2a9d8f" if nome == "Out" else "#c8c8c8") for nome in nomes}
#      sns.barplot(data=dados, x="mes", y="faturamento_mil", hue="mes", palette=cores, legend=False)
#      plt.annotate("texto", xy=(9, 104.8), xytext=(5.6, 108), arrowprops={"arrowstyle": "->"})
#    Confira: outubro 104.822,00 | média mensal 80.642,88 | março 59.998,55 (menor)
anos_completos = df[df["ano"].isin([2022, 2024, 2025])]
por_mes = anos_completos.groupby("mes")["valor_venda"].sum()
nomes = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
dados = pd.DataFrame({"mes": nomes, "faturamento_mil": por_mes.values / 1000})
cores = {nome: ("#2a9d8f" if nome == "Out" else "#c8c8c8") for nome in nomes}
media_mil = dados["faturamento_mil"].mean()

plt.figure(figsize=(10, 5))
sns.barplot(data=dados, x="mes", y="faturamento_mil", hue="mes", palette=cores, legend=False)
plt.axhline(media_mil, color="#555555", linestyle="--", linewidth=1)
plt.text(-0.4, media_mil + 1.5, f"média: R$ {media_mil:.1f} mil", ha="left", color="#555555")
plt.annotate("Outubro: R$ 104,8 mil\n30 % acima da média",
             xy=(9, 104.8), xytext=(5.6, 108),
             arrowprops={"arrowstyle": "->", "color": "#2a9d8f"}, color="#2a9d8f")
plt.ylim(0, 120)
plt.title("Outubro é o melhor mês da Zé Pequeno (anos completos: 2022, 2024 e 2025)",
          loc="left")
plt.xlabel("")
plt.ylabel("Faturamento (R$ mil)")
sns.despine()
mostrar_grafico("ex6c_depois.png")

# Resposta: mostre os dois gráficos para alguém que não conhece a base. Em qual
#           deles a pessoa entende a mensagem sem você explicar?


# 6d) Que tipo de paleta (categórica, sequencial ou divergente) você usaria em:
# Resposta: cores para os canais E-commerce e Loja Física?
# Resposta: heatmap de correlação (de -1 a +1)?
# Resposta: heatmap de faturamento ano x mês?
# Resposta: heatmap de atingimento da meta (em volta de 100 %)?
#   canal (E-commerce, Loja Física)        -> categórica (deep, muted)
#   matriz de correlação (-1 a +1)         -> divergente (coolwarm, vlag), center=0
#   faturamento ano x mês (pouco a muito)  -> sequencial (flare, rocket)
#   atingimento da meta (em volta de 100)  -> divergente, center=100

# =====================================================================
# EXERCÍCIO 7 — FacetGrid e relplot: um gráfico por grupo
# Pergunta: o padrão é o mesmo em todos os grupos?
# =====================================================================

# 7a) Grade com row="produto" e col="canal", com o histograma do valor_venda
#    em cada painel. Personalize os títulos e os eixos.
#    Dica: g = sns.FacetGrid(df, row="produto", col="canal")
#          g.map(sns.histplot, "valor_venda", bins=15)
#          g.set_titles("{row_name} | {col_name}")
#          g.set_axis_labels("Valor da venda (R$)", "Quantidade de vendas")
#    Confira: 174 | 186 | 176 | 180 vendas; mediana de Rolhas/Loja Física 2.223,50
g = sns.FacetGrid(df, row="produto", col="canal", height=3, aspect=1.4)
g.map(sns.histplot, "valor_venda", bins=15)
g.set_titles("{row_name} | {col_name}")
g.set_axis_labels("Valor da venda (R$)", "Quantidade de vendas")
g.figure.suptitle("Distribuição do valor da venda por produto e canal", y=1.03)
mostrar_grafico("ex7a_facet_produto_canal.png")
print(df.groupby(["produto", "canal"])["valor_venda"].agg(["count", "median"]))

# Resposta: os 4 grupos têm a mesma forma? Os grupos têm tamanhos parecidos?

# 7b) Um gráfico de linha do faturamento por mês para cada ano.
#    Use a tabela mensal, col="ano" e col_wrap=3.
g = sns.FacetGrid(mensal, col="ano", col_wrap=3, height=3, aspect=1.4)
g.map(sns.lineplot, "mes", "faturamento", marker="o")
g.set_titles("{col_name}")
g.set_axis_labels("Mês", "Faturamento (R$)")
mostrar_grafico("ex7b_facet_ano.png")

# Resposta: quais anos estão completos? Por que é bom todos os painéis terem
#           a mesma escala no eixo y?

# 7c) Com sns.relplot faça a dispersão de valor_venda x comissao, um painel por
#    canal (col="canal") e cor por produto (hue="produto").
g = sns.relplot(data=df, x="valor_venda", y="comissao", col="canal", hue="produto", height=4)
g.set_titles("{col_name}")
g.set_axis_labels("Valor da venda (R$)", "Comissão (R$)")
mostrar_grafico("ex7c_relplot_canal.png")

# Resposta: o produto muda a comissão?


# #####################################################################
# AULA 3 — SUBPLOTS, LAYOUTS E EXPORTAÇÃO
# #####################################################################

# =====================================================================
# EXERCÍCIO 8 — Subplots e pairplot
# Pergunta: como mostrar várias visões numa figura só?
# =====================================================================

# 8a) 1 linha x 2 colunas: histograma do valor_venda à esquerda e boxplot do
#    valor_venda por ano à direita. Um título para cada gráfico e um título geral.
#    Dica: fig, axes = plt.subplots(1, 2, figsize=(12, 5))
#          sns.histplot(..., ax=axes[0]) | axes[0].set_title(...)
#          fig.suptitle("...")
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
sns.histplot(data=df, x="valor_venda", bins=20, ax=axes[0])
axes[0].set_title("Distribuição do valor da venda")
axes[0].set_xlabel("Valor da venda (R$)")
axes[0].set_ylabel("Quantidade de vendas")
sns.boxplot(data=df, x="ano", y="valor_venda", ax=axes[1])
axes[1].set_title("Valor da venda por ano")
axes[1].set_xlabel("Ano")
axes[1].set_ylabel("Valor da venda (R$)")
fig.suptitle("Vendas da Zé Pequeno — visão geral")
mostrar_grafico("ex8a_subplots.png")


# Resposta: o que acontece se você usar plt.title("...") depois dos dois
#           gráficos? Teste.
# Resposta: o valor típico da venda muda muito de um ano para o outro?

# 8b) Dois boxplots do valor_venda lado a lado, um por produto e outro por
#    canal, com sharey=True.
#    Confira: mediana Paçoca 1.939,45 | Rolhas 2.190,00
#             mediana E-commerce 2.019,00 | Loja Física 2.103,50
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
sns.boxplot(data=df, x="produto", y="valor_venda", hue="produto", palette="muted", legend=False, ax=axes[0])
axes[0].set_title("Por produto")
sns.boxplot(data=df, x="canal", y="valor_venda", hue="canal", palette="deep", legend=False, ax=axes[1])
axes[1].set_title("Por canal")
axes[0].set_ylabel("Valor da venda (R$)")
fig.suptitle("Valor da venda: produto pesa mais que canal")
mostrar_grafico("ex8b_boxplots.png")

# Resposta: para que serve o sharey=True? O valor da venda muda mais entre
#           produtos ou entre canais?

# 8c) Pairplot das colunas valor_venda, comissao, margem_estimada com hue="canal".
#    Dica: sns.pairplot(df[["valor_venda", "comissao", "margem_estimada", "canal"]], hue="canal")
g = sns.pairplot(df[["valor_venda", "comissao", "margem_estimada", "canal"]], hue="canal")
mostrar_grafico("ex8c_pairplot_vendas.png")

# Resposta: quantos painéis aparecem? Que achados da AED da semana passada
#           aparecem neste único gráfico?

# 8d) Pairplot da tabela metas com meta, realizado, atingimento_pct,
#    hue="regional" e corner=True.
g = sns.pairplot(metas[["meta", "realizado", "atingimento_pct", "regional"]],
                 hue="regional", corner=True)
mostrar_grafico("ex8d_pairplot_metas.png")

# Resposta: onde aparecem os 39 zeros? Para que serve o corner=True?
'''
# =====================================================================
# EXERCÍCIO 9 — Exportação
# Pergunta: como entregar o gráfico pronto para o relatório?
# =====================================================================

# 9a) Crie a pasta figuras ao lado deste arquivo (exemplo resolvido).

pasta_figuras = Path(__file__).parent / "figuras"
pasta_figuras.mkdir(exist_ok=True)
'''
# 9b) Faça o gráfico de faturamento por regional (exercício 2c) com
#    fig, ax = plt.subplots(figsize=(10, 5)) e exporte em PNG (dpi=300) e em
#    SVG, os dois com bbox_inches="tight". Depois mostre o tamanho dos arquivos.
#    Dica: fig.savefig(pasta_figuras / "faturamento_por_regional.png", dpi=300, bbox_inches="tight")
#          for arquivo in pasta_figuras.glob("faturamento_por_regional.*"):
#              print(arquivo.name, arquivo.stat().st_size / 1024, "KB")
total_reg = df.groupby("regional")["valor_venda"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=total_reg.index, y=total_reg.values / 1000, color="#2a9d8f", ax=ax)
ax.set_title("Joinville, Florianópolis e Blumenau fazem 95 % das vendas")
ax.set_xlabel("")
ax.set_ylabel("Faturamento (R$ mil)")
ax.tick_params(axis="x", rotation=45)
fig.savefig(pasta_figuras / "faturamento_por_regional.png", dpi=300, bbox_inches="tight")
fig.savefig(pasta_figuras / "faturamento_por_regional.svg", bbox_inches="tight")
plt.show()
plt.close(fig)
for arquivo in sorted(pasta_figuras.glob("faturamento_por_regional.*")):
    print(f"{arquivo.name}: {arquivo.stat().st_size / 1024:,.0f} KB")


# Resposta: abra os dois arquivos e dê zoom. Qual a diferença entre PNG e SVG?
#           Quando usar cada um?

# 9c) Teste: faça um gráfico qualquer, chame plt.show() e SÓ DEPOIS
#    plt.savefig("teste.png"). Abra o arquivo.
total_reg = df.groupby("regional")["valor_venda"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=total_reg.index, y=total_reg.values / 1000, color="#2a9d8f", ax=ax)
ax.set_title("Joinville, Florianópolis e Blumenau fazem 95 % das vendas")
ax.set_xlabel("")
ax.set_ylabel("Faturamento (R$ mil)")
ax.tick_params(axis="x", rotation=45)
fig.savefig(pasta_figuras / "faturamento_por_regional.png", dpi=300, bbox_inches="tight")
fig.savefig(pasta_figuras / "faturamento_por_regional.svg", bbox_inches="tight")
plt.show()
plt.close(fig)

# Resposta: o que saiu no arquivo? Por quê? Qual a regra?

# 9d) Exporte um gráfico de linha do faturamento mensal para CADA ano, com
#    nomes descritivos: faturamento_mensal_2022.png, faturamento_mensal_2023.png...
#    Dica: for ano in sorted(mensal["ano"].unique()): ...
#          no fim de cada volta: plt.close(fig)
#    Confira: 5 arquivos novos na pasta figuras.
for ano in sorted(mensal["ano"].unique()):
    dados_ano = mensal[mensal["ano"] == ano]
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.lineplot(data=dados_ano, x="mes", y="faturamento", marker="o", ax=ax)
    ax.set_title(f"Faturamento mensal — {ano}")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Faturamento (R$)")
    ax.set_xticks(range(1, 13))
    fig.savefig(pasta_figuras / f"faturamento_mensal_{ano}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
print("Arquivos na pasta figuras:")
for arquivo in sorted(pasta_figuras.iterdir()):
    print("  ", arquivo.name)

# Resposta: para que serve o plt.close(fig) dentro do laço?
'''
# =====================================================================
# DESAFIO — Dashboard executivo da Zé Pequeno (slide 48)
# =====================================================================
# Monte um painel com fig, axes = plt.subplots(2, 2, figsize=(16, 10)):
#   axes[0, 0] -> linha temporal do faturamento mensal (tabela mensal)
#   axes[0, 1] -> heatmap do faturamento por ano e mês (exercício 5)
#   axes[1, 0] -> boxplot do valor da venda por produto e canal
#   axes[1, 1] -> dispersão valor_venda x comissao por canal
# Requisitos:
#   - tema, paleta e contexto iguais em todos os gráficos
#   - cada gráfico com um título que diz a CONCLUSÃO
#   - pelo menos uma anotação (ax.annotate)
#   - título geral (fig.suptitle) e fig.tight_layout()
#   - exportar em PNG (300 dpi) e SVG: figuras/dashboard_zepequeno.png
# Por fim, escreva 3 frases para o dono da Zé Pequeno: o que o painel mostra
# e o que ele deveria fazer. Não use termos técnicos sem explicar.
# Seu código aqui

conexao.close()
