from pathlib import Path
from typing import Sequence
from urllib.error import URLError
import matplotlib.pyplot as plt
import pandas as pd

GITHUB_RAW_BASE_URL = (
    "https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/"
    "ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/csv/"
)

# Define o caminho base de forma compatível com scripts (.py) e notebooks (Colab)
try:
    BASE_DIR = Path(__file__).resolve().parent
except NameError:
    BASE_DIR = Path.cwd()


def carregar_csv(
    nome_arquivo: str,
    base_url_raw: str | None = GITHUB_RAW_BASE_URL,
) -> pd.DataFrame:
    """Carrega CSV da pasta local, de uma URL raw opcional ou via upload no Colab."""
    caminho_local = BASE_DIR / "csv" / nome_arquivo
    if caminho_local.exists():
        print(f"[{nome_arquivo}] Carregado localmente: {caminho_local}")
        return pd.read_csv(caminho_local)

    if base_url_raw:
        url_completa = f"{base_url_raw.rstrip('/')}/{nome_arquivo}"
        try:
            df_remoto = pd.read_csv(url_completa)
            print(f"[{nome_arquivo}] Carregado via URL raw: {url_completa}")
            return df_remoto
        except (URLError, OSError, ValueError) as exc:
            print(f"[{nome_arquivo}] Falha ao baixar da URL raw ({exc}).")

    try:
        from google.colab import files
    except ImportError as exc:
        raise FileNotFoundError(
            f"Não foi possível localizar '{nome_arquivo}' localmente nem remotamente."
        ) from exc

    print(f"[{nome_arquivo}] Selecione o arquivo para upload no Colab:")
    enviados = files.upload()

    if nome_arquivo in enviados:
        return pd.read_csv(nome_arquivo)
    if enviados:
        return pd.read_csv(next(iter(enviados)))

    raise FileNotFoundError(f"Nenhum arquivo foi enviado para '{nome_arquivo}'.")


def resumir_coluna_numerica(
    serie: pd.Series,
    rotulo: str = "Variável",
    multiplicador_iqr: float = 1.5,
    exibir: bool = True,
) -> dict:
    """Calcula estatísticas descritivas e outliers pelo critério IQR para qualquer série numérica."""
    valores = pd.to_numeric(serie, errors="coerce").dropna()
    q1 = valores.quantile(0.25)
    q3 = valores.quantile(0.75)
    iqr = q3 - q1
    cerca_inferior = q1 - multiplicador_iqr * iqr
    cerca_superior = q3 + multiplicador_iqr * iqr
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

    if exibir:
        print(f"\n--- Estatísticas ({rotulo}) ---")
        print(
            f"n={resumo['contagem']} | Média={resumo['media']:.2f} | "
            f"Mediana={resumo['mediana']:.2f} | DP={resumo['desvio_padrao']:.2f}"
        )
        print(
            f"Mín={resumo['minimo']:.2f} | Máx={resumo['maximo']:.2f} | "
            f"Outliers (IQR)={resumo['outliers_qtd']} {resumo['outliers_valores']}"
        )
    return resumo


def diagnosticar_dataframe(
    df: pd.DataFrame,
    nome_base: str,
    coluna_numerica: str | None = None,
) -> dict:
    """Faz diagnóstico estrutural reutilizável (dimensões, nulos, duplicatas e métrica opcional)."""
    nulos = df.isna().sum()
    duplicadas = int(df.duplicated().sum())

    print(f"\n=========================================")
    print(f"EDA: {nome_base} | Shape: {df.shape} | Duplicadas: {duplicadas}")
    print(f"=========================================")
    print(
        nulos[nulos > 0].to_string()
        if (nulos > 0).any()
        else "Valores nulos: nenhum."
    )

    stats = None
    if coluna_numerica and coluna_numerica in df.columns:
        stats = resumir_coluna_numerica(df[coluna_numerica], rotulo=f"{nome_base} - {coluna_numerica}")

    return {"shape": df.shape, "nulos": nulos.to_dict(), "duplicadas": duplicadas, "stats": stats}


def agrupar_metricas(
    df: pd.DataFrame,
    colunas_grupo: Sequence[str],
    coluna_valor: str,
    ordenar_por: str = "media",
    exibir: bool = True,
) -> pd.DataFrame:
    """Agrega contagem, média, mediana, mínimo e máximo para quaisquer colunas de grupo e valor."""
    colunas_lista = list(colunas_grupo)
    resumo = (
        df.groupby(colunas_lista, dropna=False)[coluna_valor]
        .agg(contagem="count", media="mean", mediana="median", minimo="min", maximo="max")
        .sort_values(ordenar_por, ascending=False)
        .round(2)
    )
    if exibir:
        print(f"\n--- Agrupamento por {', '.join(colunas_lista)} ({coluna_valor}) ---")
        print(resumo.to_string())
    return resumo


def plotar_histograma(
    serie: pd.Series,
    caminho_saida: Path,
    titulo: str,
    xlabel: str,
    bins: int = 15,
    cor: str = "#2b6cb0",
) -> None:
    """Gera histograma genérico com linhas de média e mediana."""
    valores = pd.to_numeric(serie, errors="coerce").dropna()
    media = valores.mean()
    mediana = valores.median()

    plt.rcParams["figure.dpi"] = 120
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(valores, bins=bins, color=cor, edgecolor="white")
    ax.axvline(media, color="#e53e3e", linestyle="--", linewidth=1.5, label=f"Média ({media:.2f})")
    ax.axvline(mediana, color="#2f855a", linestyle="-.", linewidth=1.5, label=f"Mediana ({mediana:.2f})")
    ax.set_title(f"{titulo} (n = {len(valores)})")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Quantidade")
    ax.legend()
    plt.tight_layout()
    plt.savefig(caminho_saida)
    plt.close()
    print(f"Gráfico salvo: {caminho_saida}")


def plotar_boxplot(
    df: pd.DataFrame,
    coluna_valor: str,
    coluna_grupo: str,
    caminho_saida: Path,
    titulo: str,
    ylabel: str,
    cor_caixa: str = "#90cdf4",
    rotacao_x: int = 35,
) -> None:
    """Gera boxplot genérico ordenado pela mediana de cada categoria."""
    base = df.dropna(subset=[coluna_grupo, coluna_valor]).copy()
    base[coluna_valor] = pd.to_numeric(base[coluna_valor], errors="coerce")
    base = base.dropna(subset=[coluna_valor])

    ordem = (
        base.groupby(coluna_grupo)[coluna_valor]
        .median()
        .sort_values(ascending=False)
        .index
    )
    dados = [base[base[coluna_grupo] == categoria][coluna_valor] for categoria in ordem]

    plt.rcParams["figure.dpi"] = 120
    fig, ax = plt.subplots(figsize=(10, 5))
    bp = ax.boxplot(dados, tick_labels=ordem, patch_artist=True)
    for caixa in bp["boxes"]:
        caixa.set_facecolor(cor_caixa)
    ax.set_title(titulo)
    ax.set_xlabel(coluna_grupo)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=rotacao_x, ha="right")
    plt.tight_layout()
    plt.savefig(caminho_saida)
    plt.close()
    print(f"Gráfico salvo: {caminho_saida}")


def verificar_faixas_hr(df_q1: pd.DataFrame) -> None:
    """Regra específica deste projeto: confere se SALARY respeita MIN_SALARY e MAX_SALARY."""
    if {"SALARY", "MIN_SALARY", "MAX_SALARY"}.issubset(df_q1.columns):
        abaixo_min = int((df_q1["SALARY"] < df_q1["MIN_SALARY"]).sum())
        acima_max = int((df_q1["SALARY"] > df_q1["MAX_SALARY"]).sum())
        print(
            f"\nVerificação de faixa do cargo (HR): abaixo do MIN_SALARY={abaixo_min} | "
            f"acima do MAX_SALARY={acima_max}"
        )


def main() -> None:
    df_q1 = carregar_csv("query_01.csv")
    df_q2 = carregar_csv("query_02.csv")

    diagnosticar_dataframe(df_q1, "Query 1 - Salário por Departamento e Cargo", coluna_numerica="SALARY")
    diagnosticar_dataframe(df_q2, "Query 2 - Funcionários por Região", coluna_numerica="SALARY")
    verificar_faixas_hr(df_q1)

    if {"DEPARTMENT_NAME", "SALARY"}.issubset(df_q1.columns):
        agrupar_metricas(df_q1, ["DEPARTMENT_NAME"], "SALARY")
    if {"REGION_NAME", "SALARY"}.issubset(df_q2.columns):
        agrupar_metricas(df_q2, ["REGION_NAME"], "SALARY")
    if {"REGION_NAME", "COUNTRY_NAME", "SALARY"}.issubset(df_q2.columns):
        agrupar_metricas(df_q2, ["REGION_NAME", "COUNTRY_NAME"], "SALARY")

    pasta_graficos = BASE_DIR / "graficos"
    pasta_graficos.mkdir(parents=True, exist_ok=True)

    if "SALARY" in df_q1.columns:
        plotar_histograma(
            df_q1["SALARY"],
            pasta_graficos / "histograma_salarios.png",
            titulo="Distribuição de Salários — Base HR",
            xlabel="Salário",
        )
    if {"DEPARTMENT_NAME", "SALARY"}.issubset(df_q1.columns):
        plotar_boxplot(
            df_q1,
            coluna_valor="SALARY",
            coluna_grupo="DEPARTMENT_NAME",
            caminho_saida=pasta_graficos / "boxplot_departamento.png",
            titulo="Distribuição de Salários por Departamento (ordenado pela mediana)",
            ylabel="Salário",
            cor_caixa="#90cdf4",
        )
    if {"REGION_NAME", "SALARY"}.issubset(df_q2.columns):
        plotar_boxplot(
            df_q2,
            coluna_valor="SALARY",
            coluna_grupo="REGION_NAME",
            caminho_saida=pasta_graficos / "boxplot_regiao.png",
            titulo="Distribuição de Salários por Região",
            ylabel="Salário",
            cor_caixa="#9ae6b4",
            rotacao_x=15,
        )

    print("\nAnálise concluída com sucesso!")


if __name__ == "__main__":
    main()