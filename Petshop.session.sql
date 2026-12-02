-- SELECT * FROM itens WHERE tipo = 'servico' AND preco_atual > 50 ORDER BY preco_atual;

--SELECT forma_pagamento,status, COUNT(*) AS quantidade 
--FROM vendas WHERE status = 'concluida'
--GROUP BY forma_pagamento
--order BY quantidade DESC;

-- SELECT * 
--FROM unidades;

--select *
--FROM clientes;

--SELECT * FROM vendas
--WHERE data_venda BETWEEN '2025-04-01' AND '2025-04-30'
--ORDER BY data_venda DESC;

--SELECT 
--    v.venda_id AS venda_id,
--    c.nome AS cliente_nome,
--    u.nome AS unidade_nome,
--    v.data_venda,
--    v.status
--FROM vendas v
--JOIN clientes c ON v.cliente_id = c.cliente_id
--JOIN unidades u ON v.unidade_id = u.unidade_id
--WHERE v.data_venda BETWEEN '2025-04-01' AND '2025-04-30'
--ORDER BY v.data_venda DESC;

--SELECT u.nome AS unidade,
--ROUND(SUM(iv.quantidade * iv.preco_unitario - iv.desconto), 2) AS faturamento
--FROM vendas AS v
--JOIN unidades AS u ON v.unidade_id = u.unidade_id
--JOIN itens_venda AS iv ON v.venda_id = iv.venda_id
--WHERE v.status = 'concluida'
--GROUP BY u.nome
--ORDER BY faturamento DESC;

--SELECT c.nome AS cliente,
--ROUND(SUM(iv.quantidade * iv.preco_unitario - iv.desconto), 2) AS total_gasto
--FROM clientes AS c
--JOIN vendas AS v ON c.cliente_id = v.cliente_id
--JOIN itens_venda AS iv ON v.venda_id = iv.venda_id
--WHERE v.status = 'concluida'
--GROUP BY c.cliente_id, c.nome
--HAVING SUM(iv.quantidade * iv.preco_unitario - iv.desconto) > 400
--ORDER BY total_gasto DESC;