WITH params AS (
    SELECT 'HR' AS p_owner FROM dual
),
cols AS (
    SELECT
        c.table_name,
        c.column_name,
        c.data_type
    FROM all_tab_columns c
    CROSS JOIN params p
    WHERE c.owner = p.p_owner
),
pk_cols AS (
    SELECT
        ac.table_name,
        acc.column_name,
        COUNT(*) OVER (PARTITION BY ac.table_name, ac.constraint_name) AS qtd_cols_pk
    FROM all_constraints ac
    JOIN all_cons_columns acc
      ON ac.owner = acc.owner
     AND ac.constraint_name = acc.constraint_name
     AND ac.table_name = acc.table_name
    CROSS JOIN params p
    WHERE ac.owner = p.p_owner
      AND ac.constraint_type IN ('P', 'U')
),
destino_pk_simples AS (
    SELECT DISTINCT
        table_name,
        column_name
    FROM pk_cols
    WHERE qtd_cols_pk = 1
),
-- Ligacoes: tabela_filha (possui *_ID/ID_*) -> tabela_pai (possui a chave como PK simples/UK)
links_pk AS (
    SELECT DISTINCT
        c1.table_name  AS tabela_filha,
        c1.column_name AS coluna_chave,
        d.table_name   AS tabela_pai
    FROM cols c1
    JOIN destino_pk_simples d
      ON c1.column_name = d.column_name
     AND c1.table_name <> d.table_name
    WHERE REGEXP_LIKE(UPPER(c1.column_name), '(^ID_|_ID$)')
      AND NOT EXISTS (
          SELECT 1
          FROM destino_pk_simples d_self
          WHERE d_self.table_name  = c1.table_name
            AND d_self.column_name = c1.column_name
      )
),
-- Fallback caso o schema nao tenha PK/UK declaradas
links_fallback AS (
    SELECT DISTINCT
        c1.table_name  AS tabela_filha,
        c1.column_name AS coluna_chave,
        c2.table_name  AS tabela_pai
    FROM cols c1
    JOIN cols c2
      ON c1.column_name = c2.column_name
     AND c1.table_name <> c2.table_name
    WHERE NOT EXISTS (SELECT 1 FROM links_pk)
      AND REGEXP_LIKE(UPPER(c1.column_name), '(^ID_|_ID$)')
      AND UPPER(c1.column_name) NOT IN (
          UPPER(c1.table_name) || '_ID',
          'ID_' || UPPER(c1.table_name)
      )
),
links_unificados AS (
    SELECT tabela_filha, coluna_chave, tabela_pai FROM links_pk
    UNION
    SELECT tabela_filha, coluna_chave, tabela_pai FROM links_fallback
),
perfil AS (
    SELECT
        table_name,
        SUM(CASE
            WHEN data_type IN ('NUMBER', 'FLOAT', 'BINARY_FLOAT', 'BINARY_DOUBLE')
             AND NOT REGEXP_LIKE(UPPER(column_name), '(^ID_|_ID$)')
            THEN 1 ELSE 0
        END) AS qtd_medidas,
        SUM(CASE
            WHEN data_type LIKE 'DATE%' OR data_type LIKE 'TIMESTAMP%'
            THEN 1 ELSE 0
        END) AS qtd_datas
    FROM cols
    GROUP BY table_name
),
-- Quantidade de pais que cada tabela filha referencia (para classificar FATO x DIMENSAO)
qtd_pais_por_filha AS (
    SELECT
        tabela_filha,
        COUNT(DISTINCT tabela_pai) AS qtd_pais
    FROM links_unificados
    GROUP BY tabela_filha
),
-- Quantidade de filhas que referenciam cada tabela pai
qtd_filhas_por_pai AS (
    SELECT
        tabela_pai,
        COUNT(DISTINCT tabela_filha) AS qtd_filhas
    FROM links_unificados
    GROUP BY tabela_pai
),
classificacao AS (
    SELECT
        t.table_name,
        CASE
            WHEN NVL(qp.qtd_pais, 0) >= 2 THEN 'FATO'
            WHEN NVL(qp.qtd_pais, 0) = 1
             AND NVL(qf.qtd_filhas, 0) = 0
             AND (NVL(p.qtd_medidas, 0) + NVL(p.qtd_datas, 0)) >= 1 THEN 'FATO'
            ELSE 'DIMENSAO'
        END AS tipo_tabela
    FROM all_tables t
    CROSS JOIN params p
    LEFT JOIN qtd_pais_por_filha qp ON t.table_name = qp.tabela_filha
    LEFT JOIN qtd_filhas_por_pai qf ON t.table_name = qf.tabela_pai
    LEFT JOIN perfil p              ON t.table_name = p.table_name
    WHERE t.owner = p.p_owner
),
-- Conexoes exibidas na linha da tabela PAI: COLUNA_CHAVE -> TABELA_FILHA
conexoes_no_pai AS (
    SELECT
        lu.tabela_pai,
        LISTAGG(
            DISTINCT lu.coluna_chave || ' -> ' || lu.tabela_filha,
            ' | '
        ) WITHIN GROUP (ORDER BY lu.tabela_filha, lu.coluna_chave) AS conexoes_texto
    FROM links_unificados lu
    GROUP BY lu.tabela_pai
)
SELECT
    cl.table_name AS nome_tabela,
    cl.tipo_tabela,
    NVL(cnp.conexoes_texto, 'Sem conexao filha') AS conexoes
FROM classificacao cl
LEFT JOIN conexoes_no_pai cnp
  ON cl.table_name = cnp.tabela_pai
ORDER BY
    cl.tipo_tabela,
    cl.table_name;