import base64
from pathlib import Path
from urllib.error import URLError
import pandas as pd
import json
import zlib
import requests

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


def gerar_codigo_mermaid(
    nome_arquivo_csv: str,
    direcao: str = "LR",
    inverter_conexoes: bool = False,
    agrupar_por_tipo: bool = True,
    base_url_raw: str | None = GITHUB_RAW_BASE_URL,
) -> str:
  """Gera código Mermaid com fluxo Dimensão -> Fato e rótulos (DIMENSÃO) e (FATO)."""
  df = carregar_csv(nome_arquivo_csv, base_url_raw=base_url_raw)

  tipos_tabelas: dict[str, str] = {}
  mapa_nomes_upper: dict[str, str] = {}

  for _, row in df.iterrows():
    if pd.notna(row.get("NOME_TABELA")):
      nome = str(row["NOME_TABELA"]).strip()
      tipo = str(row.get("TIPO_TABELA", "")).strip().upper()
      tipos_tabelas[nome] = tipo
      mapa_nomes_upper[nome.upper()] = nome

  linhas = [f"flowchart {direcao}"]
  linhas.append(
      "    classDef fato"
      " fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c;"
  )
  linhas.append(
      "    classDef dimensao"
      " fill:#e3f2fd,stroke:#1565c0,stroke-width:1.5px,color:#0d47a1;"
  )
  linhas.append("")

  def formatar_no(tabela: str, tipo: str, indent: str = "    ") -> str:
    if tipo == "FATO":
      return f'{indent}{tabela}{{"{tabela}<br/>(FATO)"}}:::fato'
    if tipo == "DIMENSAO":
      return f'{indent}{tabela}[("{tabela}<br/>(DIMENSÃO)")]:::dimensao'
    return f'{indent}{tabela}["{tabela}"]'

  dimensoes = [t for t, tp in tipos_tabelas.items() if tp == "DIMENSAO"]
  fatos = [t for t, tp in tipos_tabelas.items() if tp == "FATO"]
  outros = [
      t for t, tp in tipos_tabelas.items() if tp not in ("DIMENSAO", "FATO")
  ]

  if agrupar_por_tipo and (dimensoes or fatos):
    if dimensoes:
      linhas.append("    subgraph DIMENSOES [Dimensões]")
      for t in dimensoes:
        linhas.append(formatar_no(t, "DIMENSAO", indent="        "))
      linhas.append("    end")
      linhas.append("")

    if fatos:
      linhas.append("    subgraph FATOS [Tabelas Fato]")
      for t in fatos:
        linhas.append(formatar_no(t, "FATO", indent="        "))
      linhas.append("    end")
      linhas.append("")

    for t in outros:
      linhas.append(formatar_no(t, tipos_tabelas[t], indent="    "))
  else:
    for t, tp in tipos_tabelas.items():
      linhas.append(formatar_no(t, tp, indent="    "))

  linhas.append("")

  termos_sem_conexao = (
      "sem conexao",
      "sem conexão",
      "sem dependencia",
      "sem dependência",
  )

  for _, row in df.iterrows():
    if pd.isna(row.get("NOME_TABELA")) or pd.isna(row.get("CONEXOES")):
      continue

    tabela_atual = str(row["NOME_TABELA"]).strip()
    conexoes_str = str(row["CONEXOES"]).strip()

    if not conexoes_str or conexoes_str.lower() in ("nan", "nenhuma"):
      continue

    for item_raw in conexoes_str.split("|"):
      item = item_raw.strip()
      if not item:
        continue

      if any(termo in item.lower() for termo in termos_sem_conexao):
        continue

      if "->" not in item:
        continue

      parte_esq, parte_dir = [p.strip() for p in item.split("->", 1)]

      # Caso 1: parte_esq é uma tabela e parte_dir é outra (ex.: DIM_X -> FATO_Y)
      if parte_esq.upper() in mapa_nomes_upper and parte_dir.upper() in mapa_nomes_upper:
        no_a = mapa_nomes_upper[parte_esq.upper()]
        no_b = mapa_nomes_upper[parte_dir.upper()]
        rotulo = ""
      # Caso 2: parte_esq é o rótulo/chave e parte_dir é a tabela referenciada (ex.: CHAVE -> TABELA)
      elif parte_dir.upper() in mapa_nomes_upper:
        no_a = tabela_atual
        no_b = mapa_nomes_upper[parte_dir.upper()]
        rotulo = parte_esq
      else:
        continue

      origem, destino = (no_b, no_a) if inverter_conexoes else (no_a, no_b)

      if rotulo:
        linhas.append(f'    {origem} -->|"{rotulo}"| {destino}')
      else:
        linhas.append(f"    {origem} --> {destino}")

  return "\n".join(linhas)


def exportar_markdown(
    codigo_mermaid: str,
    arquivo_saida: str | Path = "schema_fluxo.md",
) -> None:
    """Salva o diagrama dentro de um arquivo Markdown compatível com o GitHub."""
    caminho_saida = Path(arquivo_saida)
    if not caminho_saida.is_absolute():
        caminho_saida = BASE_DIR / caminho_saida

    conteudo_md = (
        "# Arquitetura e Fluxo de Dados\n\n"
        "Este diagrama foi gerado automaticamente a partir do mapeamento de tabelas e dependências.\n\n"
        "```mermaid\n"
        f"{codigo_mermaid}\n"
        "```\n"
    )
    caminho_saida.write_text(conteudo_md, encoding="utf-8")
    print(f"✅ Arquivo Markdown salvo com sucesso em: {caminho_saida}")


def exportar_imagem(
    codigo_mermaid: str,
    arquivo_saida: str | Path = "schema_fluxo.png",
    formato: str = "png",
) -> None:
    """Renderiza o código Mermaid em imagem (png, jpeg, webp ou svg) via Mermaid.ink (formato pako)."""
    caminho_saida = Path(arquivo_saida)
    if not caminho_saida.is_absolute():
        caminho_saida = BASE_DIR / caminho_saida

    # 1. Monta o JSON no formato esperado pelo Mermaid Live / Mermaid.ink
    estado = {
        "code": codigo_mermaid,
        "mermaid": {"theme": "default"},
    }
    json_bytes = json.dumps(estado, separators=(",", ":")).encode("utf-8")

    # 2. Comprime com zlib (compatível com pako) e codifica em Base64 URL-safe sem "="
    comprimido = zlib.compress(json_bytes, level=9)
    b64 = base64.urlsafe_b64encode(comprimido).decode("ascii").rstrip("=")
    payload_pako = f"pako:{b64}"

    # 3. Monta a URL conforme a documentação do mermaid.ink
    fmt = formato.lower()
    if fmt == "svg":
        url = f"https://mermaid.ink/svg/{payload_pako}"
    else:
        # Aceita png, jpeg ou webp
        url = f"https://mermaid.ink/img/{payload_pako}?type={fmt}"

    resposta = requests.get(url, timeout=30)

    if resposta.status_code == 200:
        caminho_saida.write_bytes(resposta.content)
        print(f"✅ Imagem salva com sucesso em: {caminho_saida}")
    else:
        print(f"❌ Erro ao gerar imagem. Status HTTP: {resposta.status_code}")
        print(f"Detalhe: {resposta.text[:200]}")


if __name__ == "__main__":
    arquivo_csv = "query_00.csv"
    diagrama = gerar_codigo_mermaid(arquivo_csv, direcao="LR")
    exportar_markdown(diagrama, "schema_fluxo.md")
    exportar_imagem(diagrama, "schema_fluxo.png", formato="png")