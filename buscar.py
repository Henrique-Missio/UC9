"""Script herdado: busca itens de um kit pelo nome.

Uso: python buscar.py KIT TRECHO
Relatos do suporte:
- python buscar.py 1 "D'Avila" termina com erro de sintaxe do MySQL;
- python buscar.py 1 "' OR 1=1 -- " mostra itens do kit 2.
"""
import sys

from kits.banco import conexao_banco, ler_config
from kits.repositorio import buscar_itens


def main():
    if len(sys.argv) != 3:
        print("Uso: python buscar.py KIT TRECHO")
        sys.exit(1)

    try:
        kit_id = int(sys.argv[1])
    except ValueError:
        print("KIT deve ser um número inteiro.")
        sys.exit(1)

    trecho = sys.argv[2]
    config = ler_config("mysql")

    with conexao_banco(config) as con:
        itens = buscar_itens(con, kit_id, trecho)

    if not itens:
        print("Nenhum item encontrado.")
        return

    for linha in itens:
        print(linha)


if __name__ == "__main__":
    main()
