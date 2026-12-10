"""Três técnicos retiram 1 Notebook ao mesmo tempo, com saldo 2: duas retiradas passam e uma é recusada."""
import threading

from kits.banco import conexao_banco
from kits.regras import QuantidadeInvalida
from kits.repositorio import retirar

ITEM = 2  # Notebook do kit 1


def saldo():
    # Leia a quantidade do ITEM numa conexão própria.
    with conexao_banco() as con:
        cur = con.cursor()
        cur.execute('SELECT quantidade FROM item WHERE id = %s', (ITEM,))
        linha = cur.fetchone()
        if linha is None:
            raise LookupError(f'Item com id {ITEM} não encontrado.')
        return int(linha[0])


def main():
    # 1. Ponha o saldo do ITEM em 2 e mostre "Saldo antes: N".
    with conexao_banco() as con:
        cur = con.cursor()
        cur.execute('UPDATE item SET quantidade = %s WHERE id = %s', (2, ITEM))

    antes = saldo()
    print(f'Saldo antes: {antes}')
    
    # 2. Crie três threads; cada uma espera na mesma threading.Barrier(3) e retira 1,
    #    na sua própria conexão. Conte as aceitas e as recusadas (QuantidadeInvalida).
    largada = threading.Barrier(3)
    lock = threading.Lock()
    contadores = {'aceitas': 0, 'recusadas': 0}

    def tecnico():
        largada.wait()
        try:
            with conexao_banco() as con:
                retirar(con, ITEM, 1)
            with lock:
                contadores['aceitas'] += 1
        except QuantidadeInvalida:
            with lock:
                contadores['recusadas'] += 1

    threads = [threading.Thread(target=tecnico) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    aceitas = contadores['aceitas']
    recusadas = contadores['recusadas']

    # 3. Mostre "Retiradas aceitas: N", "Retiradas recusadas: N" e "Saldo depois: N".
    depois = saldo()
    print(f'Retiradas aceitas: {aceitas}')
    print(f'Retiradas recusadas: {recusadas}')
    print(f'Saldo depois: {depois}')
    
    # 4. Mostre "Estoque confere" se depois == antes - aceitas; senão, "ERRO: uma retirada se perdeu".
    if depois == antes - aceitas:
        print('Estoque confere')
    else:
        print('ERRO: uma retirada se perdeu')


if __name__ == '__main__':
    main()
