.headers on
.mode column

SELECT 'Jogos duplicados' AS check;
SELECT data, COUNT(*) qtd
FROM games
GROUP BY data
HAVING COUNT(*) > 1;

SELECT 'Jogos sem jogadores' AS check;
SELECT g.game_id, g.data
FROM games g
LEFT JOIN player_game pg ON pg.game_id = g.game_id
WHERE pg.player_id IS NULL;
