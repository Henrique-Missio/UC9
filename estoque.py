"""Script herdado: retira e remove itens e kits pelo id.

Uso: python estoque.py retirar ITEM_ID QUANTIDADE
     python estoque.py remover ITEM_ID
     python estoque.py remover-kit KIT_ID
Relatos do suporte:
- remover Cabo apagou o Cabo do kit 1 e também o do kit 2;
- dois técnicos retiraram 1 Notebook cada, ao mesmo tempo, e o banco descontou só 1;
- retirar os 2 Notebooks terminou com Check constraint 'item_chk_1' is violated.
"""
import sys
from kits.repositorio import retirar as retirar_no_banco
from kits.repositorio import KitComItens, remover_item, remover_kit
from kits.regras import QuantidadeInvalida
from kits.banco import conexao_banco


USO = (
    'Uso: python estoque.py retirar ITEM_ID QUANTIDADE\n'
    '     python estoque.py remover ITEM_ID\n'
    '     python estoque.py remover-kit KIT_ID'
)


def retirar(con, item_id, quantidade, confirmar=input):
    cur = con.cursor()
    cur.execute('SELECT nome, quantidade FROM item WHERE id = %s', (item_id,))
    linha = cur.fetchone()
    cur.close()
    if linha is None:
        raise LookupError(f'Item com id {item_id} não encontrado.')
    nome, saldo = linha
    if quantidade <= 0 or quantidade > saldo:
        raise QuantidadeInvalida(f'Não dá para retirar {quantidade} de {nome} (id {item_id}): há {saldo} em estoque.')
    resposta = confirmar(f'{nome}: {saldo} em estoque. Retirar {quantidade}? (s/n) ')
    if resposta != 's':
        return saldo
    return retirar_no_banco(con, item_id, quantidade)

def remover(con, item_id):
    remover_item(con, item_id)


def main(argumentos):
    try:
        comando = argumentos[0]
        numeros = [int(texto) for texto in argumentos[1:]]
    except (IndexError, ValueError):
        print(USO)
        return 2

    try:
        with conexao_banco() as con:
            if comando == 'retirar' and len(numeros) == 2:
                print('Novo saldo:', retirar(con, numeros[0], numeros[1]))
            elif comando == 'remover' and len(numeros) == 1:
                remover(con, numeros[0])
                print('Removido.')
            elif comando == 'remover-kit' and len(numeros) == 1:
                remover_kit(con, numeros[0])
                print('Kit removido.')
            else:
                print(USO)
                return 2
    except (LookupError, QuantidadeInvalida, KitComItens) as erro:
        print(f'Recusado: {erro}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
