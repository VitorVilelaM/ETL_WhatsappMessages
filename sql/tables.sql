.headers on
.mode column


CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT UNIQUE,
    gols_vermelho INTEGER,
    gols_azul INTEGER,
    vencedor TEXT
);

CREATE TABLE IF NOT EXISTS player_game (
    game_id INTEGER,
    player_id INTEGER,
    time TEXT,
    gols INTEGER DEFAULT 0,
    PRIMARY KEY (game_id, player_id),
    FOREIGN KEY (game_id) REFERENCES games(game_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id)
);