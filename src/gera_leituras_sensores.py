"""
gera_leituras_sensores_v2.py

Versao v2 do gerador. Mantem a mesma logica e distribuicao de dados da v1,
mas emite o CSV em padrao brasileiro:
    - Separador de campo: ponto-e-virgula (;)
    - Separador decimal: virgula (,)

Motivo da v2: o Oracle SQL Developer rodando em locale pt-BR interpreta
o ponto do CSV original como separador de milhares, removendo-o silenciosamente
durante a importacao (5.7 vira 57, 58.6 vira 586). O CSV em padrao
brasileiro elimina a ambiguidade.

Regras de decisao da bomba e cronograma da fazenda permanecem identicos
a v1 (3 ciclos de seca, 2 episodios de chuva prevista, 1 periodo encharcado,
resto em zona intermediaria, 720 leituras em 30 dias).
"""

import csv
import random
from datetime import datetime, timedelta

random.seed(42)

ARQ_SAIDA = "leituras_sensores_v2.csv"
DATA_INICIO = datetime(2026, 4, 1, 0, 0, 0)
TOTAL_HORAS = 720

SEGMENTOS = [
    {"ini": 0,   "fim": 48,  "tipo": "intermediaria"},
    {"ini": 48,  "fim": 96,  "tipo": "seca"},
    {"ini": 96,  "fim": 144, "tipo": "intermediaria"},
    {"ini": 144, "fim": 156, "tipo": "chuva"},
    {"ini": 156, "fim": 192, "tipo": "intermediaria"},
    {"ini": 192, "fim": 240, "tipo": "seca"},
    {"ini": 240, "fim": 288, "tipo": "intermediaria"},
    {"ini": 288, "fim": 336, "tipo": "encharcado"},
    {"ini": 336, "fim": 360, "tipo": "intermediaria"},
    {"ini": 360, "fim": 372, "tipo": "chuva"},
    {"ini": 372, "fim": 420, "tipo": "intermediaria"},
    {"ini": 420, "fim": 468, "tipo": "seca"},
    {"ini": 468, "fim": 720, "tipo": "intermediaria"},
]


def tipo_da_hora(h):
    for s in SEGMENTOS:
        if s["ini"] <= h < s["fim"]:
            return s["tipo"]
    return "intermediaria"


def gera_umidade(tipo, hora_no_segmento, duracao_segmento):
    if tipo == "seca":
        progresso = hora_no_segmento / max(duracao_segmento, 1)
        base = 55 - progresso * 30
        ruido = random.uniform(-3, 3)
        valor = max(20.0, min(55.0, base + ruido))
    elif tipo == "encharcado":
        valor = random.uniform(72, 92)
    elif tipo == "chuva":
        valor = random.uniform(45, 65)
    else:
        valor = random.uniform(42, 68)
    return round(valor, 1)


def gera_ph():
    r = random.random()
    if r < 0.6:
        valor = random.uniform(5.5, 6.3)
    elif r < 0.85:
        valor = random.uniform(4.8, 5.5) if random.random() < 0.5 else random.uniform(6.3, 7.0)
    else:
        valor = random.uniform(4.5, 4.8) if random.random() < 0.5 else random.uniform(7.0, 7.5)
    return round(valor, 1)


def gera_nutriente(probabilidade_presenca):
    return "S" if random.random() < probabilidade_presenca else "N"


def decide_bomba(umidade, ph, n, p, k, chuva):
    if chuva == "S":
        return "DES", "Chuva prevista, irrigacao bloqueada"
    if umidade < 40:
        return "LIG", "Umidade baixa, irrigacao acionada"
    if umidade > 70:
        return "DES", "Umidade alta, irrigacao dispensada"
    ph_ideal = 5.5 <= ph <= 6.3
    tem_pk = (p == "S") or (k == "S")
    if ph_ideal and tem_pk:
        return "LIG", "Umidade intermediaria, pH ideal e nutriente presente"
    if not ph_ideal:
        return "DES", "Umidade intermediaria, pH fora da faixa ideal"
    return "DES", "Umidade intermediaria, mas falta P e K"


def fmt_decimal(valor):
    """Converte float para string com virgula como separador decimal."""
    return str(valor).replace(".", ",")


def main():
    linhas = []
    seg_atual = None
    inicio_seg = 0

    for h in range(TOTAL_HORAS):
        tipo = tipo_da_hora(h)
        if tipo != seg_atual:
            seg_atual = tipo
            inicio_seg = h

        duracao_seg = next(
            (s["fim"] - s["ini"] for s in SEGMENTOS if s["ini"] <= h < s["fim"]),
            1,
        )
        hora_no_seg = h - inicio_seg

        dt_leitura = DATA_INICIO + timedelta(hours=h)
        umidade = gera_umidade(tipo, hora_no_seg, duracao_seg)
        ph = gera_ph()
        n = gera_nutriente(0.55)
        p = gera_nutriente(0.50)
        k = gera_nutriente(0.50)
        chuva = "S" if tipo == "chuva" else "N"
        status, motivo = decide_bomba(umidade, ph, n, p, k, chuva)

        linhas.append({
            "id_leitura": h + 1,
            "dt_leitura": dt_leitura.strftime("%Y-%m-%d %H:%M:%S"),
            "umidade_solo": fmt_decimal(umidade),
            "ph_solo": fmt_decimal(ph),
            "nitrogenio": n,
            "fosforo": p,
            "potassio": k,
            "chuva_prevista": chuva,
            "status_bomba": status,
            "motivo_decisao": motivo,
        })

    with open(ARQ_SAIDA, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(linhas[0].keys()),
            delimiter=";",
        )
        writer.writeheader()
        writer.writerows(linhas)

    print(f"Arquivo gerado: {ARQ_SAIDA}")
    print(f"Total de linhas: {len(linhas)}")


if __name__ == "__main__":
    main()
