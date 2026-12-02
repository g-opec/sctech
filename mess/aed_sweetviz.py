from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
import sweetviz as sv
import pandas as pd
import seaborn as sns


# Troque pelo caminho do banco no seu computador
caminho_banco = Path("C:/Users/JK/Desktop/py/sctech/mess/zepequeno_dw.sqlite")
if not caminho_banco.exists():
    raise FileNotFoundError(f"Banco não encontrado: {caminho_banco}")

conexao = sqlite3.connect(caminho_banco)
df = pd.read_sql_query("SELECT * FROM vw_vendas_completas", conexao)

# Análise completa
report = sv.analyze (df)

# Salvar relatório HTML
report.show_html ("relatorio_sweetviz.html")
