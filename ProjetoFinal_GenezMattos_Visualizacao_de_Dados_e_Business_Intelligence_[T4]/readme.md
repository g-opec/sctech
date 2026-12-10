# 📊 Projeto Final Avaliativo - Módulo 1 - Semana 13
## Visualização de Dados e Business Intelligence [T4]

---

## 📋 1. Contextualização
Este projeto consiste na extração, organização e **Análise Exploratória de Dados (AED)** de informações de Recursos Humanos a partir do esquema **HR** no **FreeSQL**. O objetivo é simular uma rotina analítica de apoio à área de RH, investigando a distribuição salarial, a relação entre cargos e departamentos e os padrões de remuneração por região geográfica.

---

## 🎯 2. O Desafio e Estrutura da Solução
A proposta contempla a execução de duas consultas SQL sobre o esquema `HR` (cada uma utilizando **pelo menos dois `LEFT JOIN`** e um **filtro `WHERE` simples**), a exportação dos resultados para CSV e a análise em Python:

1. **Query 1 — Salário por Departamento e Cargo (`query_01.sql` → `query_01.csv`):** Relaciona `EMPLOYEES` com `DEPARTMENTS` e `JOBS` para analisar remuneração, faixas salariais (`MIN_SALARY` e `MAX_SALARY`), setores e cargos.
2. **Query 2 — Funcionários por Região (`query_02.sql` → `query_02.csv`):** Relaciona `EMPLOYEES` com `DEPARTMENTS`, `LOCATIONS`, `COUNTRIES` e `REGIONS` para avaliar salários e distribuição geográfica (cidade, estado/província, país e região).
3. **Análise Exploratória e Gráficos (`analise.py`):** Carrega os arquivos CSV usando lógica em cascata (caminho local ao lado do script → URL raw do GitHub → `files.upload()` no Google Colab), realiza inspeção inicial (`info`, nulos, duplicatas), calcula **média, mediana, mínimo e máximo**, avalia *outliers* pelo critério **IQR** e gera histograma e boxplots.
4. **Apresentação em Vídeo (até 7 minutos):** Demonstração técnica do código e dos resultados respondendo às perguntas orientadoras da atividade.

---

## 🗄️ 3. Base de Dados (Esquema HR) e Tabelas Utilizadas
Os dados foram extraídos do banco **FreeSQL** utilizando as seguintes tabelas do esquema `HR`:
- **`HR.EMPLOYEES`:** Dados dos colaboradores, cargos (`JOB_ID`), salários (`SALARY`) e departamentos (`DEPARTMENT_ID`).
- **`HR.DEPARTMENTS`:** Departamentos/setores da empresa (`DEPARTMENT_NAME`) e vínculos de localidade (`LOCATION_ID`).
- **`HR.JOBS`:** Cargos (`JOB_TITLE`) e limites salariais mínimo (`MIN_SALARY`) e máximo (`MAX_SALARY`).
- **`HR.LOCATIONS`:** Endereços, cidades (`CITY`) e estados/províncias (`STATE_PROVINCE`).
- **`HR.COUNTRIES`:** Países (`COUNTRY_NAME`) vinculados às localidades.
- **`HR.REGIONS`:** Regiões geográficas (`REGION_NAME`) associadas aos países.

### Arquitetura e Fluxo de Dados (`schema_fluxo.md`)
A partir da inspeção estrutural (`query_00`) e do mapeamento de dependências (`schema_fluxo.md`), `EMPLOYEES` atua como tabela fato central para as análises salariais, organizacionais e geográficas:

```mermaid
flowchart LR
    classDef fato fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c;
    classDef dimensao fill:#e3f2fd,stroke:#1565c0,stroke-width:1.5px,color:#0d47a1;

    subgraph DIMENSOES [Dimensões]
        COUNTRIES[("COUNTRIES<br/>(DIMENSÃO)")]:::dimensao
        DEPARTMENTS[("DEPARTMENTS<br/>(DIMENSÃO)")]:::dimensao
        JOBS[("JOBS<br/>(DIMENSÃO)")]:::dimensao
        LOCATIONS[("LOCATIONS<br/>(DIMENSÃO)")]:::dimensao
        REGIONS[("REGIONS<br/>(DIMENSÃO)")]:::dimensao
    end

    subgraph FATOS [Tabelas Fato]
        EMPLOYEES{"EMPLOYEES<br/>(FATO)"}:::fato
        JOB_HISTORY{"JOB_HISTORY<br/>(FATO)"}:::fato
    end

    COUNTRIES -->|"COUNTRY_ID"| LOCATIONS
    DEPARTMENTS -->|"DEPARTMENT_ID"| EMPLOYEES
    DEPARTMENTS -->|"DEPARTMENT_ID"| JOB_HISTORY
    JOBS -->|"JOB_ID"| EMPLOYEES
    JOBS -->|"JOB_ID"| JOB_HISTORY
    LOCATIONS -->|"LOCATION_ID"| DEPARTMENTS
    REGIONS -->|"REGION_ID"| COUNTRIES
    EMPLOYEES -->|"EMPLOYEE_ID"| JOB_HISTORY
```    
### Construção do Fluxo (pre_analise_bd.py)
A contrução do fluxo foi feito via script py de uma forma em que ele possa ser utilizado em outros schemas do freesql para ter uma pré analise dos tipos de tabelas fato ou dimensão seguindo o fluxo de conexões entre as tabelas.

---

## 💻 4. Requisitos Técnicos
- **Banco de Dados e Linguagem de Consulta:** FreeSQL (esquema `HR`) e SQL (`SELECT`, `LEFT JOIN`, `WHERE`)
- **Linguagem:** Python 3.x
- **Bibliotecas Externas:** `pandas`, `matplotlib`, `requests` (e `google.colab` quando executado no Google Colab)
- **Módulos da Biblioteca Padrão (Python):** `pathlib`, `urllib.error`, `typing`, `base64`, `json`, `zlib`
- **Versionamento e Documentação:** Git, GitHub e Markdown

## 📂 Estrutura do Repositório

<details>
<summary>📁 <b>csv/</b> (arquivos csv extraidos do FreeSql)</summary>

Pasta destinada ao armazenamento dos arquivos csv extraidos do FreeSql.

🗎 *[query_00](./csv/query_00.csv) (arquivo query_00.csv do projeto)*

🗎 *[query_01](./csv/query_01.csv) (arquivo query_01.csv do projeto)*

🗎 *[query_02](./csv/query_02.csv) (arquivo query_02.csv do projeto)*

---
</details>

<details>
<summary>📁 <b>graficos/</b> (Imagens dos graficos)</summary>

Pasta destinada ao armazenamento de imagens dos graficos gerados.

🗎 *[boxplot_departamento](./graficos/boxplot_departamento.png) (arquivo boxplot_departamento.png do projeto)*

🗎 *[boxplot_regiao](./graficos/boxplot_regiao.png) (arquivo boxplot_regiao.png do projeto)*

🗎 *[histograma_salarios](./graficos/histograma_salarios.png) (arquivo histograma_salarios.png do projeto)*

---
</details>

<details>
<summary>📁 <b>sql/</b> (arquivos sql utilzados no FreeSql)</summary>

Pasta destinada ao armazenamento dos arquivos sql utilzados no FreeSql.

🗎 *[query_00](./sql/query_00.sql) (arquivo query_00.sql do projeto)*

🗎 *[query_01](./sql/query_01.sql) (arquivo query_01.sql do projeto)*

🗎 *[query_02](./sql/query_02.sql) (arquivo query_02.sql do projeto)*

---
</details>

🗎 *[pre_analise_bd.py](./pre_analise_bd.py) (Pré analise do banco)*

🗎 *[analise.py](./analise.py) (Analise dos dados)*

🗎 *[schema_fluxo.md](./schema_fluxo.md) (arquivo gerado na pré analise para utilzação no readme)*

🗎 *[schema_fluxo.png](./schema_fluxo.png) (arquivo imagem gerada na pré analise)*

🗎 *[readme](./readme.md) (arquivo readme do projeto)*

---

## 🚀 5. Como Executar o Projeto

### Passo 1: Consultas SQL e Exportação CSV
1. Acesse o ambiente do **FreeSQL** e selecione o esquema **HR**.
2. Execute as consultas contidas em `query_01.sql` e `query_02.sql`.
3. Exporte os resultados como `query_01.csv` e `query_02.csv` na pasta do projeto.

### Passo 2: Execução da Análise em Python
1. Certifique-se de ter as dependências instaladas:
   `pip install pandas matplotlib`
2. Execute o script:
   `python analise.py`

### Lógica de Carregamento e Fallback no `analise.py`
Para evitar caminhos fixos manuais e permitir execução local ou em nuvem, o `analise.py` utiliza a função `carregar_csv(nome_arquivo)` na seguinte ordem:
1. **Pasta local do script:** verifica `Path(__file__).resolve().parent / nome_arquivo` e lê diretamente via `pd.read_csv(...)` se existir.
2. **URL raw do GitHub:** caso não esteja na pasta local, tenta carregar de `https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/{nome_arquivo}`.
3. **Upload no Google Colab:** se não houver arquivo local nem acesso remoto, aciona `google.colab.files.upload()` para envio interativo do arquivo na sessão.

---

## 💡 6. Principais Resultados e Insights com Visualizações
Com base na execução do `analise.py` sobre `query_01.csv` e `query_02.csv` (**107 registros** cada, sem linhas duplicadas), destacam-se os seguintes resultados:

1. **Estatísticas Salariais Gerais (`query_01.csv` e `query_02.csv`):** A base apresenta **107 colaboradores** com **média salarial de 6.461,83**, **mediana de 6.200,00**, **desvio padrão de 3.909,58**, **valor mínimo de 2.100,00** e **valor máximo de 24.000,00**. A distribuição tem assimetria à direita, concentrando a maioria dos salários nas faixas mais baixas.

![Histograma de Distribuição de Salários](https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/graficos/histograma_salarios.png)

2. **Análise de Outliers (Critério IQR):** Com $Q_1 = 3.100,00$, $Q_3 = 8.900,00$ e $\text{IQR} = 5.800,00$, a cerca superior é **17.600,00** (cerca inferior: **-5.600,00**). Identifica-se **1 outlier global** no conjunto (`24.000`, `EMPLOYEE_ID = 100`, `Executive`), puxando a média acima da mediana.
3. **Valores Nulos e Integridade das Faixas Salariais:** O uso de `LEFT JOIN` preservou todos os 107 funcionários, incluindo o registro sem departamento e região (`EMPLOYEE_ID = 178`, salário `7.000`), resultando em **1 valor nulo** em `DEPARTMENT_NAME` na Query 1 e **1 nulo** em `DEPARTMENT_NAME`, `CITY`, `COUNTRY_NAME` e `REGION_NAME` (além de **2 nulos** em `STATE_PROVINCE`) na Query 2. Todos os 107 colaboradores permanecem dentro de seus limites `MIN_SALARY` e `MAX_SALARY`.
4. **Comparação por Departamento (`query_01.csv`):** `Executive` registra a maior média (**19.333,33**) e mediana (**17.000,00**), seguido por `Accounting` (média **10.154,00**; mediana **10.154,00**). `Shipping` tem o maior quadro (**45 funcionários**, média **3.475,56** e mediana **3.100,00**), e `Purchasing` apresenta mediana de **2.850,00** (média **4.150,00**).

![Boxplot de Salários por Departamento](https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/graficos/boxplot_departamento.png)

5. **Comparação por Região (`query_02.csv`):** `Americas` reúne **70 funcionários** (68 nos EUA e 2 no Canadá), com média de **5.191,66** e mediana de **3.300,00** (salários de `2.100` a `24.000`). `Europe` reúne **36 funcionários** (35 no Reino Unido e 1 na Alemanha), com média de **8.916,67** e mediana de **8.900,00** (salários de `6.100` a `14.000`), além de **1 registro** sem região definida (`7.000`).

![Boxplot de Salários por Região](https://raw.githubusercontent.com/g-opec/sctech/refs/heads/master/ProjetoFinal_GenezMattos_Visualizacao_de_Dados_e_Business_Intelligence_%5BT4%5D/graficos/boxplot_regiao.png)
