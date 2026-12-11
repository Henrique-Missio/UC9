"""Script herdado: transfere unidades de um item para outro kit e anota no histórico.

Uso: python transferir.py ITEM_ID KIT_DESTINO QUANTIDADE
Relatos do suporte:
- transferir 1 Cabo do item 1 para o kit 9, que não existe, mostrou Falhou, mas o kit 1 ficou com um Cabo a menos;
- duas pessoas trocando Cabos entre os kits 1 e 2 ao mesmo tempo: algumas transferências mostraram Falhou
  com Deadlock found, e a contagem de Cabos não fechou no fim do dia.
"""
import sys

from kits.banco import em_transacao
from kits.regras import QuantidadeInvalida
from kits.repositorio import transferir

USO = "Uso: python transferir.py ITEM_ID KIT_DESTINO QUANTIDADE"

def main(argumentos):
    if len(argumentos) != 3:
        print(USO)
        return

    try:
        item_id = int(argumentos[0])
        kit_destino = int(argumentos[1])
        quantidade = int(argumentos[2])
    except ValueError:
        print(USO)
        return

    try:
        em_transacao(lambda con: transferir(
            con, item_id, kit_destino, quantidade))
        print("Transferido.")
    except (LookupError, ValueError, QuantidadeInvalida) as erro:
        print(f"Recusado: {erro}")


if __name__ == '__main__':
    main(sys.argv[1:])
