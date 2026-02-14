.headers on
.mode column

DROP VIEW IF EXISTS vw_partidas_por_jogador;
DROP VIEW IF EXISTS vw_gols_por_jogador;
DROP VIEW IF EXISTS vw_vitorias_por_jogador;
DROP VIEW IF EXISTS vw_aproveitamento_jogador;

CREATE VIEW vw_partidas_por_jogador AS
SELECT
    p.player_id,
    p.nome,
    COUNT(DISTINCT pg.game_id) AS partidas
FROM players p
JOIN player_game pg ON pg.player_id = p.player_id
GROUP BY p.player_id, p.nome;

CREATE VIEW vw_gols_por_jogador AS
SELECT
    p.player_id,
    p.nome,
    SUM(pg.gols) AS gols,
    DENSE_RANK() OVER ( ORDER BY sum(pg.gols) DESC) as ranking
FROM players p
JOIN player_game pg ON pg.player_id = p.player_id
GROUP BY p.player_id, p.nome;

CREATE VIEW vw_vitorias_por_jogador AS
SELECT
    p.player_id,
    p.nome,
    COUNT(*) AS vitorias,
    DENSE_RANK() OVER (ORDER BY count(*) DESC) as ranking
FROM player_game pg
JOIN players p ON p.player_id = pg.player_id
JOIN games g ON g.game_id = pg.game_id
WHERE
    (pg.time = 'VERMELHO' AND UPPER(g.vencedor) = 'VERMELHO')
    OR
    (pg.time = 'AZUL' AND UPPER(g.vencedor) = 'AZUL')
GROUP BY p.player_id, p.nome;

CREATE VIEW vw_aproveitamento_jogador AS
SELECT
    p.nome,
    COUNT(
        CASE
            WHEN (pg.time = 'VERMELHO' AND g.vencedor = 'Vermelho')
              OR (pg.time = 'AZUL' AND g.vencedor = 'Azul')
            THEN 1
        END
    ) * 1.0 / COUNT(*) AS aproveitamento
FROM player_game pg
JOIN players p ON p.player_id = pg.player_id
JOIN games g ON g.game_id = pg.game_id
GROUP BY p.player_id, p.nome;
