-- consultas.sql
-- Consultas exploratorias sobre a tabela LEITURAS_SENSORES
-- FarmTech Solutions, Fase 3 Cap 1, banco Oracle
--
-- Execute cada bloco com Ctrl+Enter. Tire um print de cada resultado
-- para o relatorio.

-- 1) Confirmar a importacao: total de linhas
SELECT COUNT(*) AS total_leituras FROM LEITURAS_SENSORES;


-- 2) Amostra dos 10 primeiros registros
SELECT *
FROM LEITURAS_SENSORES
WHERE id_leitura <= 10
ORDER BY id_leitura;


-- 3) Distribuicao do status da bomba
SELECT status_bomba,
       COUNT(*) AS qtd,
       ROUND(COUNT(*) * 100 / 720, 1) AS percentual
FROM LEITURAS_SENSORES
GROUP BY status_bomba
ORDER BY qtd DESC;


-- 4) Distribuicao dos motivos de decisao (hierarquia das 4 regras)
SELECT motivo_decisao,
       COUNT(*) AS qtd,
       ROUND(COUNT(*) * 100 / 720, 1) AS percentual
FROM LEITURAS_SENSORES
GROUP BY motivo_decisao
ORDER BY qtd DESC;


-- 5) Estatisticas descritivas de umidade e pH
SELECT ROUND(MIN(umidade_solo), 1)  AS umid_min,
       ROUND(AVG(umidade_solo), 1)  AS umid_media,
       ROUND(MAX(umidade_solo), 1)  AS umid_max,
       ROUND(MIN(ph_solo), 2)       AS ph_min,
       ROUND(AVG(ph_solo), 2)       AS ph_media,
       ROUND(MAX(ph_solo), 2)       AS ph_max
FROM LEITURAS_SENSORES;


-- 6) Eventos criticos: umidade abaixo de 30 por cento
SELECT id_leitura, dt_leitura, umidade_solo, ph_solo, status_bomba, motivo_decisao
FROM LEITURAS_SENSORES
WHERE umidade_solo < 30
ORDER BY umidade_solo;


-- 7) Agregacao diaria: quantas horas a bomba ficou ligada por dia
SELECT TO_CHAR(dt_leitura, 'YYYY-MM-DD') AS dia,
       SUM(CASE WHEN status_bomba = 'LIG' THEN 1 ELSE 0 END) AS horas_irrigando,
       SUM(CASE WHEN status_bomba = 'DES' THEN 1 ELSE 0 END) AS horas_paradas,
       ROUND(AVG(umidade_solo), 1) AS umid_media,
       ROUND(AVG(ph_solo), 2) AS ph_medio
FROM LEITURAS_SENSORES
GROUP BY TO_CHAR(dt_leitura, 'YYYY-MM-DD')
ORDER BY dia;
