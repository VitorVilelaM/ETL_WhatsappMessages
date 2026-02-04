import re

def collect_data():
    blocos = []
    bloco_atual = None
    palavras_chave = ["ESCALAÇÃO", "RESULTADO"]

    with open("./raw/data.txt", "r", encoding="utf-8") as f:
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

def parse_escalacao(bloco):
    data = None
    time_vermelho = []
    time_azul = []

    estado = None

    for linha in bloco["conteudo"]:
        linha = linha.strip()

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
    vitoria = None

    estado = None

    for linha in bloco["conteudo"]:
        linha = linha.strip()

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
            gols_vermelho.append(linha)
            jogador, gols = linha.split('-')
            total_vermelho += int(gols)
        elif estado == "AZUL":
            gols_azul.append(linha)
            total_azul += int(gols)

    if gols_azul > gols_vermelho:
        vitoria = "Azul"
    elif gols_vermelho > gols_azul:
        vitoria = "Vermelho"
    else:
        vitoria = "Empate"

    result = {
        "data": data,
        "gols_vermelho": gols_vermelho,
        "gols_azul": gols_azul,
        "total_vermelho": total_vermelho,
        "total_azul": total_azul,
        "resultado": vitoria

    }
    return result


escalacoes = []
results = []

silver_data = collect_data()

for bloco in silver_data:
    if bloco["tipo"] == "ESCALAÇÃO":
        escalacoes.append(parse_escalacao(bloco))

    if bloco["tipo"] == "RESULTADO":
        results.append(parse_results(bloco))

print(results)


