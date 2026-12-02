from pathlib import Path
from urllib.error import URLError
import matplotlib.pyplot as plt
import pandas as pd

GITHUB_RAW_BASE_URL = (
    "https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/"
    "ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/"
)


def carregar_csv(nome_arquivo: str) -> pd.DataFrame:
    """Tenta ler o CSV da pasta local, depois do GitHub raw e, por fim, via upload no Colab."""
    caminho_local = Path(__file__).resolve().parent / nome_arquivo
    if caminho_local.exists():
        print(f"[{nome_arquivo}] Carregado localmente: {caminho_local}")
        return pd.read_csv(caminho_local)

    url_raw = f"{GITHUB_RAW_BASE_URL}{nome_arquivo}"
    try:
        df_remoto = pd.read_csv(url_raw)
        print(f"[{nome_arquivo}] Carregado via GitHub raw: {url_raw}")
        return df_remoto
    except (URLError, OSError, ValueError) as exc:
        print(f"[{nome_arquivo}] Falha ao baixar do GitHub raw ({exc}).")

    try:
        from google.colab import files
    except ImportError as exc:
        raise FileNotFoundError(
            f"Não foi possível localizar '{nome_arquivo}' localmente nem no GitHub raw."
        ) from exc

    print(f"[{nome_arquivo}] Selecione o arquivo para upload no Colab:")
    enviados = files.upload()

    if nome_arquivo in enviados:
        return pd.read_csv(nome_arquivo)
    if enviados:
        primeiro_arquivo = next(iter(enviados))
        return pd.read_csv(primeiro_arquivo)

    raise FileNotFoundError(f"Nenhum arquivo foi enviado para '{nome_arquivo}'.")


def calcular_estatisticas_salariais(serie: pd.Series, rotulo: str) -> dict:
    """Calcula média, mediana, desvio padrão, mínimo, máximo e outliers pelo método IQR."""
    valores = pd.to_numeric(serie, errors="coerce").dropna()
    q1 = valores.quantile(0.25)
    q3 = valores.quantile(0.75)
    iqr = q3 - q1
    cerca_inferior = q1 - 1.5 * iqr
    cerca_superior = q3 + 1.5 * iqr
    outliers = valores[(valores < cerca_inferior) | (valores > cerca_superior)]

    resumo = {
        "contagem": int(len(valores)),
        "media": float(valores.mean()),
        "mediana": float(valores.median()),
        "desvio_padrao": float(valores.std()),
        "minimo": float(valores.min()),
        "maximo": float(valores.max()),
        "q1": float(q1),
        "q3": float(q3),
        "iqr": float(iqr),
        "cerca_inferior": float(cerca_inferior),
        "cerca_superior": float(cerca_superior),
        "outliers_qtd": int(len(outliers)),
        "outliers_valores": outliers.tolist(),
    }

    print(f"\n--- Estatísticas Salariais: {rotulo} ---")
    print(f"Total de registros válidos: {resumo['contagem']}")
    print(f"Média:          {resumo['media']:.2f}")
    print(f"Mediana:        {resumo['mediana']:.2f}")
    print(f"Desvio padrão:  {resumo['desvio_padrao']:.2f}")
    print(f"Mínimo:         {resumo['minimo']:.2f}")
    print(f"Máximo:         {resumo['maximo']:.2f}")
    print(
        f"Q1: {resumo['q1']:.2f} | Q3: {resumo['q3']:.2f} | IQR: {resumo['iqr']:.2f} | "
        f"Limites IQR: [{resumo['cerca_inferior']:.2f}, {resumo['cerca_superior']:.2f}]"
    )
    print(
        f"Outliers (IQR): {resumo['outliers_qtd']} registro(s) -> "
        f"{resumo['outliers_valores']}"
    )
    return resumo


def executar_eda(df: pd.DataFrame, nome_base: str) -> None:
    """Executa inspeção estrutural, diagnóstico de nulos/duplicatas e estatísticas."""
    print(f"\n==========================================")
    print(f"EDA: {nome_base}")
    print(f"==========================================")
    print(f"Dimensões (linhas, colunas): {df.shape}")
    print("Colunas:", list(df.columns))
    print("\nTipos de dados:")
    print(df.dtypes)

    nulos = df.isna().sum()
    print("\nValores nulos por coluna:")
    print(nulos[nulos > 0] if (nulos > 0).any() else "Nenhum valor nulo encontrado.")

    duplicadas = int(df.duplicated().sum())
    print(f"\nLinhas duplicadas: {duplicadas}")

    if "SALARY" in df.columns:
        calcular_estatisticas_salariais(df["SALARY"], nome_base)

    # Verificação de faixa salarial quando MIN_SALARY e MAX_SALARY existem (Query 1)
    if {"SALARY", "MIN_SALARY", "MAX_SALARY"}.issubset(df.columns):
        abaixo_min = int((df["SALARY"] < df["MIN_SALARY"]).sum())
        acima_max = int((df["SALARY"] > df["MAX_SALARY"]).sum())
        print(
            f"Verificação de faixa do cargo: abaixo do MIN_SALARY = {abaixo_min} | "
            f"acima do MAX_SALARY = {acima_max}"
        )


def exibir_agrupamentos(df_q1: pd.DataFrame, df_q2: pd.DataFrame) -> None:
    """Exibe resumos salariais por departamento (Query 1) e por região/país (Query 2)."""
    if {"DEPARTMENT_NAME", "SALARY"}.issubset(df_q1.columns):
        print("\n--- Resumo por Departamento (Query 1) ---")
        dept_resumo = (
            df_q1.groupby("DEPARTMENT_NAME", dropna=False)["SALARY"]
            .agg(contagem="count", media="mean", mediana="median", minimo="min", maximo="max")
            .sort_values("media", ascending=False)
        )
        print(dept_resumo.round(2).to_string())

    if {"REGION_NAME", "SALARY"}.issubset(df_q2.columns):
        print("\n--- Resumo por Região (Query 2) ---")
        reg_resumo = (
            df_q2.groupby("REGION_NAME", dropna=False)["SALARY"]
            .agg(contagem="count", media="mean", mediana="median", minimo="min", maximo="max")
            .sort_values("media", ascending=False)
        )
        print(reg_resumo.round(2).to_string())

    if {"REGION_NAME", "COUNTRY_NAME", "SALARY"}.issubset(df_q2.columns):
        print("\n--- Resumo por Região e País (Query 2) ---")
        pais_resumo = (
            df_q2.groupby(["REGION_NAME", "COUNTRY_NAME"], dropna=False)["SALARY"]
            .agg(contagem="count", media="mean", mediana="median", minimo="min", maximo="max")
            .sort_values("media", ascending=False)
        )
        print(pais_resumo.round(2).to_string())


def gerar_graficos(df_q1: pd.DataFrame, df_q2: pd.DataFrame) -> None:
    """Gera histograma e boxplots e salva na pasta 'graficos' ao lado do script."""
    pasta_graficos = Path(__file__).resolve().parent / "graficos"
    pasta_graficos.mkdir(parents=True, exist_ok=True)
    plt.rcParams["figure.dpi"] = 120

    # 1. Histograma de distribuição salarial com linhas de média e mediana
    if "SALARY" in df_q1.columns:
        salarios = pd.to_numeric(df_q1["SALARY"], errors="coerce").dropna()
        media = salarios.mean()
        mediana = salarios.median()

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(salarios, bins=15, color="#2b6cb0", edgecolor="white")
        ax.axvline(media, color="#e53e3e", linestyle="--", linewidth=1.5, label=f"Média ({media:.2f})")
        ax.axvline(mediana, color="#2f855a", linestyle="-.", linewidth=1.5, label=f"Mediana ({mediana:.2f})")
        ax.set_title(f"Distribuição de Salários — Base HR (n = {len(salarios)})")
        ax.set_xlabel("Salário")
        ax.set_ylabel("Quantidade de Funcionários")
        ax.legend()
        plt.tight_layout()
        caminho_hist = pasta_graficos / "histograma_salarios.png"
        plt.savefig(caminho_hist)
        plt.close()
        print(f"Gráfico salvo: {caminho_hist}")

    # 2. Boxplot por departamento ordenado pela mediana
    if {"DEPARTMENT_NAME", "SALARY"}.issubset(df_q1.columns):
        df_dept = df_q1.dropna(subset=["DEPARTMENT_NAME", "SALARY"]).copy()
        df_dept["SALARY"] = pd.to_numeric(df_dept["SALARY"], errors="coerce")
        df_dept = df_dept.dropna(subset=["SALARY"])

        ordem_dept = (
            df_dept.groupby("DEPARTMENT_NAME")["SALARY"]
            .median()
            .sort_values(ascending=False)
            .index
        )
        dados_dept = [df_dept[df_dept["DEPARTMENT_NAME"] == d]["SALARY"] for d in ordem_dept]

        fig, ax = plt.subplots(figsize=(10, 5))
        bp = ax.boxplot(dados_dept, tick_labels=ordem_dept, patch_artist=True)
        for caixa in bp["boxes"]:
            caixa.set_facecolor("#90cdf4")
        ax.set_title("Distribuição de Salários por Departamento (ordenado pela mediana)")
        ax.set_xlabel("Departamento")
        ax.set_ylabel("Salário")
        plt.xticks(rotation=35, ha="right")
        plt.tight_layout()
        caminho_bp_dept = pasta_graficos / "boxplot_departamento.png"
        plt.savefig(caminho_bp_dept)
        plt.close()
        print(f"Gráfico salvo: {caminho_bp_dept}")

    # 3. Boxplot por região ordenado pela mediana
    if {"REGION_NAME", "SALARY"}.issubset(df_q2.columns):
        df_reg = df_q2.dropna(subset=["REGION_NAME", "SALARY"]).copy()
        df_reg["SALARY"] = pd.to_numeric(df_reg["SALARY"], errors="coerce")
        df_reg = df_reg.dropna(subset=["SALARY"])

        ordem_reg = (
            df_reg.groupby("REGION_NAME")["SALARY"]
            .median()
            .sort_values(ascending=False)
            .index
        )
        dados_reg = [df_reg[df_reg["REGION_NAME"] == r]["SALARY"] for r in ordem_reg]

        fig, ax = plt.subplots(figsize=(7, 4.5))
        bp2 = ax.boxplot(dados_reg, tick_labels=ordem_reg, patch_artist=True)
        for caixa in bp2["boxes"]:
            caixa.set_facecolor("#9ae6b4")
        ax.set_title("Distribuição de Salários por Região")
        ax.set_xlabel("Região")
        ax.set_ylabel("Salário")
        plt.tight_layout()
        caminho_bp_reg = pasta_graficos / "boxplot_regiao.png"
        plt.savefig(caminho_bp_reg)
        plt.close()
        print(f"Gráfico salvo: {caminho_bp_reg}")


def main() -> None:
    df_q1 = carregar_csv("query_01.csv")
    df_q2 = carregar_csv("query_02.csv")

    executar_eda(df_q1, "Query 1 - Salário por Departamento e Cargo")
    executar_eda(df_q2, "Query 2 - Funcionários por Região")
    exibir_agrupamentos(df_q1, df_q2)
    gerar_graficos(df_q1, df_q2)
    print("\nAnálise concluída com sucesso!")


if __name__ == "__main__":
    main()