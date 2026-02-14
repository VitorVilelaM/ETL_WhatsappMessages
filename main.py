import re
import sqlite3
import unicodedata


def collect_data(path="./raw/data.txt"):
    blocos = []
    bloco_atual = None
    palavras_chave = ["ESCALAÇÃO", "RESULTADO"]

    with open(path, "r", encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()

            if not linha:
                continue

            if any(p in linha for p in palavras_chave):
                if bloco_atual:
                    blocos.append(bloco_atual)

                tipo = "ESCALAÇÃO" if "ESCALAÇÃO" in linha else "RESULTADO"
                bloco_atual = {
                    "tipo": tipo,
                    "conteudo": []
                }
            else:
                if bloco_atual:
                    bloco_atual["conteudo"].append(linha)

    if bloco_atual:
        blocos.append(bloco_atual)

    return blocos


def remover_acentos_agudos(texto):
    if not isinstance(texto, str):
        return texto
    
    decompesed = unicodedata.normalize("NFD", texto)

    filtered = "".join(
        char for char in decompesed
        if char != "\u0301"
    )

    return unicodedata.normalize("NFC", filtered)

def remover_mensagem_editada(texto):
    if not isinstance(texto, str):
        return texto

    return texto.replace("<Mensagem editada>", "").strip()

def parse_escalacao(bloco):
    data = None
    time_vermelho = []
    time_azul = []
    estado = None

    for linha in bloco["conteudo"]:
        linha = linha.strip()

        linha = remover_acentos_agudos(linha)
        linha = remover_mensagem_editada(linha)

        if re.match(r"\d{2}/\d{2}/\d{4}", linha):
            data = linha
            continue

        if linha.upper() == "TIME VERMELHO":
            estado = "VERMELHO"
            continue

        if linha.upper() == "TIME AZUL":
            estado = "AZUL"
            continue

        if estado == "VERMELHO":
            time_vermelho.append(linha)
        elif estado == "AZUL":
            time_azul.append(linha)

    return {
        "data": data,
        "time_vermelho": time_vermelho,
        "time_azul": time_azul
    }

def parse_results(bloco):
    data = None
    gols_vermelho = []
    gols_azul = []
    total_vermelho = 0
    total_azul = 0
    estado = None

    for linha in bloco["conteudo"]:
        linha = linha.strip()

        linha = remover_acentos_agudos(linha)
        linha = remover_mensagem_editada(linha)

        if re.match(r"\d{2}/\d{2}/\d{4}", linha):
            data = linha
            continue

        if linha.upper() == "TIME VERMELHO":
            estado = "VERMELHO"
            continue

        if linha.upper() == "TIME AZUL":
            estado = "AZUL"
            continue

        if "-" in linha:
            nome, gols = linha.split("-", 1)
            nome = nome.strip()
            gols = int(gols.strip())

            if estado == "VERMELHO":
                gols_vermelho.append((nome, gols))
                total_vermelho += gols
            elif estado == "AZUL":
                gols_azul.append((nome, gols))
                total_azul += gols

    if total_vermelho > total_azul:
        vencedor = "VERMELHO"
    elif total_azul > total_vermelho:
        vencedor = "AZUL"
    else:
        vencedor = "EMPATE"

    return {
        "data": data,
        "gols_vermelho": gols_vermelho,
        "gols_azul": gols_azul,
        "total_vermelho": total_vermelho,
        "total_azul": total_azul,
        "resultado": vencedor
    }

def get_or_create_player(cursor, nome):
    cursor.execute(
        "INSERT OR IGNORE INTO players (nome) VALUES (?)",
        (nome,)
    )
    cursor.execute(
        "SELECT player_id FROM players WHERE nome = ?",
        (nome,)
    )
    return cursor.fetchone()[0]
 
def upsert_game(cursor, result):
    cursor.execute("""
        INSERT INTO games (data, gols_vermelho, gols_azul, vencedor)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(data) DO UPDATE SET
            gols_vermelho = excluded.gols_vermelho,
            gols_azul = excluded.gols_azul,
            vencedor = excluded.vencedor
    """, (
        result["data"],
        result["total_vermelho"],
        result["total_azul"],
        result["resultado"]
    ))

    cursor.execute(
        "SELECT game_id FROM games WHERE data = ?",
        (result["data"],)
    )
    return cursor.fetchone()[0]

def upsert_game_minimal(cursor, data):
    cursor.execute("""
        INSERT INTO games (data)
        VALUES (?)
        ON CONFLICT(data) DO NOTHING
    """, (data,))

    cursor.execute("SELECT game_id FROM games WHERE data = ?", (data,))
    return cursor.fetchone()[0]

def run_pipeline():
    silver_data = collect_data()

    escalacoes = []
    resultados = []

    for bloco in silver_data:
        if bloco["tipo"] == "ESCALAÇÃO":
            escalacoes.append(parse_escalacao(bloco))
        elif bloco["tipo"] == "RESULTADO":
            resultados.append(parse_results(bloco))

    conn = sqlite3.connect("./db/pelada.db")
    cursor = conn.cursor()

    cursor.execute("SELECT data FROM games")
    datas_existentes = {row[0] for row in cursor.fetchall()}

    resultados = [r for r in resultados if r["data"] not in datas_existentes]

    for result in resultados:
        game_id = upsert_game(cursor, result)

        for item in result["gols_vermelho"]:
            nome, gols = item
            player_id = get_or_create_player(cursor, nome)

            cursor.execute("""
                INSERT INTO player_game (game_id, player_id, time, gols)
                VALUES (?, ?, 'VERMELHO', ?)
                ON CONFLICT(game_id, player_id) DO UPDATE SET
                    gols = excluded.gols
            """, (game_id, player_id, int(gols)))

        for item in result["gols_azul"]:
            nome, gols = item
            player_id = get_or_create_player(cursor, nome)

            cursor.execute("""
                INSERT INTO player_game (game_id, player_id, time, gols)
                VALUES (?, ?, 'AZUL', ?)
                ON CONFLICT(game_id, player_id) DO UPDATE SET
                    gols = excluded.gols
            """, (game_id, player_id, int(gols)))

    for esc in escalacoes:
        game_id = upsert_game_minimal(cursor, esc["data"])

        for nome in esc["time_vermelho"]:
            player_id = get_or_create_player(cursor, nome)
            cursor.execute("""
                INSERT OR IGNORE INTO player_game
                (game_id, player_id, time, gols)
                VALUES (?, ?, ?, 0)
            """, (game_id, player_id, "VERMELHO"))

        for nome in esc["time_azul"]:
            player_id = get_or_create_player(cursor, nome)
            cursor.execute("""
                INSERT OR IGNORE INTO player_game
                (game_id, player_id, time, gols)
                VALUES (?, ?, ?, 0)
            """, (game_id, player_id, "AZUL"))


    cursor.execute("SELECT COUNT(*) FROM games")
    print("Jogos:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM players")
    print("Players:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM player_game")
    print("Player x Game:", cursor.fetchone()[0])

    conn.commit()
    conn.close()

if __name__ == "__main__":
    run_pipeline()
