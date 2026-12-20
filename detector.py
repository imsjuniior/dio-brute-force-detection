"""Análise local de eventos sintéticos, sem conexões de rede."""
import csv
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

JANELA = timedelta(minutes=5)


def detectar(eventos):
    grupos = defaultdict(deque)
    for hora, servico, origem, conta, resultado in sorted(eventos, key=lambda e: e[0]):
        if resultado != "falha":
            continue
        fila = grupos[servico, origem]
        while fila and hora - fila[0][0] > JANELA:
            fila.popleft()
        anteriores = [nome for _, nome in fila]
        fila.append((hora, conta))
        if anteriores.count(conta) == 4:
            yield hora, servico, origem, "5 falhas na conta " + conta
        if conta not in anteriores and len(set(anteriores)) == 4:
            yield hora, servico, origem, "falhas em 5 contas distintas"


def ler():
    with Path(__file__).with_name("eventos.csv").open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            yield (datetime.fromisoformat(linha["hora"]), linha["servico"],
                   linha["origem"], linha["conta"], linha["resultado"])


if __name__ == "__main__":
    eventos = list(ler())
    alertas = list(detectar(eventos))
    print(f"{len(eventos)} eventos | {len(alertas)} alertas")
    for hora, servico, origem, detalhe in alertas:
        print(hora.time(), servico, origem, detalhe, sep=" | ")
