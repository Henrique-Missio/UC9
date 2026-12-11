"""Dois técnicos trocam Cabos entre os kits ao mesmo tempo, em sentidos opostos: nenhum Cabo some nem aparece."""
import threading

from kits.banco import conexao_banco, em_transacao
from kits.repositorio import transferir

CABO_KIT_1, CABO_KIT_2 = 1, 3
VEZES = 5


def consultar(sql, valores=()):
    # Rode a consulta numa conexão própria e devolva o primeiro valor como int.
    with conexao_banco() as con:
        cur = con.cursor()
        try:
            cur.execute(sql, valores)
            linha = cur.fetchone()
            return int(linha[0]) if linha is not None and linha[0] is not None else 0
        finally:
            cur.close()


def main():
    # 1. Ponha os dois Cabos com 10 e mostre "Cabos antes: N" (a soma dos Cabos).
    #    Guarde também quantas movimentações já existem.
    # 2. Crie dois técnicos (threads) que esperam na mesma threading.Barrier(2):
    #    um transfere 1 Cabo do CABO_KIT_1 para o kit 2, VEZES vezes; o outro, do CABO_KIT_2 para o kit 1.
    #    Cada transferência é um em_transacao próprio. Conte as feitas e as que terminaram com erro.
    # 3. Mostre "Transferências feitas: N", "Transferências com erro: N", "Cabos depois: N"
    #    e "Movimentações novas: N".
    # 4. Mostre "Total confere" se a soma não mudou e há uma movimentação nova por transferência feita;
    #    senão, "ERRO: o estoque não fecha".

    with conexao_banco() as con:
        cur = con.cursor()
        try:
            cur.execute("UPDATE item SET quantidade = 10 WHERE id IN (%s, %s)",
                        (CABO_KIT_1, CABO_KIT_2),)
        finally:
            cur.close()

    soma_antes = consultar("SELECT COALESCE(SUM(quantidade), 0) FROM item WHERE id IN (%s, %s)",
                           (CABO_KIT_1, CABO_KIT_2),)
    movimentacoes_antes = consultar("SELECT COUNT(*) FROM movimentacao")
    print(f"Cabos antes: {soma_antes}")

    largada = threading.Barrier(2)
    lock = threading.Lock()
    feitas = 0
    erros = 0

    def tecnico(item_origem, kit_destino):
        nonlocal feitas, erros
        largada.wait()
        for _ in range(VEZES):
            try:
                em_transacao(lambda con, orig=item_origem, dest=kit_destino: transferir(con, orig, dest, 1))
            except Exception:
                with lock:
                    erros += 1
            else:
                with lock:
                    feitas += 1

    t1 = threading.Thread(target=tecnico, args=(CABO_KIT_1, 2))
    t2 = threading.Thread(target=tecnico, args=(CABO_KIT_2, 1))

    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    soma_depois = consultar("SELECT COALESCE(SUM(quantidade), 0) FROM item WHERE id IN (%s, %s)",
                            (CABO_KIT_1, CABO_KIT_2),)
    movimentacoes_depois = consultar("SELECT COUNT(*) FROM movimentacao")
    movimentacoes_novas = movimentacoes_depois - movimentacoes_antes

    print(f"Transferências feitas: {feitas}")
    print(f"Transferências com erro: {erros}")
    print(f"Cabos depois: {soma_depois}")
    print(f"Movimentações novas: {movimentacoes_novas}")

    if soma_depois == soma_antes and movimentacoes_novas == feitas:
        print("Total confere")
    else:
        print("ERRO: o estoque não fecha")


if __name__ == '__main__':
    main()