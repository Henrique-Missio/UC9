"""Testes da transferência entre kits: cada teste recria as tabelas no kits_teste."""
import threading
import unittest

import mysql.connector

from kits.banco import conexao_banco, em_transacao
from kits.regras import QuantidadeInvalida
from kits.repositorio import transferir
from tests.test_repositorio import TESTE, comandos

ESTOQUE_INICIAL = [(1, 1, 'Cabo', 3), (2, 1, 'Notebook', 2), (3, 2, 'Cabo', 5)]


def deadlock():
    return mysql.connector.errors.InternalError(msg='Deadlock found when trying to get lock', errno=1213)


class TestTransferencia(unittest.TestCase):
    def setUp(self):
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            for script in ('esquema.sql', 'dados.sql'):
                for comando in comandos(script):
                    cur.execute(comando)

    def consultar(self, sql, valores=()):
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            cur.execute(sql, valores)
            return cur.fetchall()

    def estoque(self):
        return self.consultar('SELECT id, kit_id, nome, quantidade FROM item ORDER BY id')

    def historico(self):
        return self.consultar('SELECT item_origem_id, item_destino_id, quantidade FROM movimentacao ORDER BY id')

    def transferir(self, item_id, kit_destino, quantidade):
        return em_transacao(lambda con: transferir(con, item_id, kit_destino, quantidade), TESTE)

    def test_soma_no_item_de_mesmo_nome_do_destino(self):
        self.assertEqual(self.transferir(1, 2, 2), 3)
        self.assertEqual(self.estoque(), [(1, 1, 'Cabo', 1), (2, 1, 'Notebook', 2), (3, 2, 'Cabo', 7)])
        self.assertEqual(self.historico(), [(1, 3, 2)])

    def test_cria_o_item_quando_o_destino_nao_tem(self):
        novo = self.transferir(2, 2, 2)
        self.assertEqual(self.consultar('SELECT kit_id, nome, quantidade FROM item WHERE id = %s', (novo,)),
                         [(2, 'Notebook', 2)])
        self.assertEqual(self.consultar('SELECT quantidade FROM item WHERE id = 2'), [(0,)])
        self.assertEqual(self.historico(), [(2, novo, 2)])

    def test_duas_transferencias_do_mesmo_item_ao_mesmo_tempo(self):
        largada = threading.Barrier(2)
        resultados = []

        def tecnico():
            largada.wait()
            try:
                self.transferir(1, 2, 2)
                resultados.append('transferida')
            except QuantidadeInvalida:
                resultados.append('recusada')
            except Exception as erro:
                resultados.append(repr(erro))

        tecnicos = [threading.Thread(target=tecnico) for _ in range(2)]
        for t in tecnicos:
            t.start()
        for t in tecnicos:
            t.join()
        self.assertEqual(sorted(resultados), ['recusada', 'transferida'])
        self.assertEqual(self.consultar('SELECT quantidade FROM item WHERE id IN (1, 3) ORDER BY id'), [(1,), (7,)])

    def test_deadlock_roda_a_operacao_inteira_de_novo_numa_conexao_nova(self):
        conexoes = []

        def operacao(con):
            conexoes.append(con)
            if len(conexoes) == 1:
                raise deadlock()
            return 'feito'

        self.assertEqual(em_transacao(operacao, TESTE), 'feito')
        self.assertEqual(len(conexoes), 2)
        self.assertIsNot(conexoes[0], conexoes[1])

    # Complete: transferir mais que o saldo levanta QuantidadeInvalida, e nada muda: nem o estoque, nem o histórico.

    # Complete: transferir para um kit que não existe levanta LookupError, e nada muda:
    # o saldo da origem continua o mesmo e o histórico continua vazio.

    # Complete: em_transacao não tenta de novo um erro que não é deadlock (a operação roda uma vez só),
    # e desiste depois da terceira vítima de deadlock, deixando o erro 1213 seguir.

    def test_saldo_insuficiente_nao_muda_nada(self):
        with self.assertRaises(QuantidadeInvalida):
            self.transferir(1, 2, 99)
        self.assertEqual(self.estoque(), ESTOQUE_INICIAL)
        self.assertEqual(self.historico(), [])

    def test_kit_destino_inexistente_levanta_lookup_error_e_nao_muda_nada(self):
        with self.assertRaises(LookupError):
            self.transferir(1, 999, 2)
        self.assertEqual(self.consultar('SELECT quantidade FROM item WHERE id = 1'), [(3,)])
        self.assertEqual(self.historico(), [])

    def test_em_transacao_nao_repete_erro_que_nao_e_deadlock_e_desiste_apos_tres_deadlocks(self):
        execucoes_erro_comum = 0

        def operacao_erro_comum(con):
            nonlocal execucoes_erro_comum
            execucoes_erro_comum += 1
            raise mysql.connector.errors.IntegrityError(msg='Cannot add or update a child row', errno=1452)

        with self.assertRaises(mysql.connector.errors.IntegrityError) as ctx_erro_comum:
            em_transacao(operacao_erro_comum, TESTE)
        self.assertEqual(ctx_erro_comum.exception.errno, 1452)
        self.assertEqual(execucoes_erro_comum, 1)

        execucoes_deadlock = 0

        def operacao_tres_deadlocks(con):
            nonlocal execucoes_deadlock
            execucoes_deadlock += 1
            raise deadlock()

        with self.assertRaises(mysql.connector.errors.InternalError) as ctx_deadlock:
            em_transacao(operacao_tres_deadlocks, TESTE, tentativas=3)
        self.assertEqual(ctx_deadlock.exception.errno, 1213)
        self.assertEqual(execucoes_deadlock, 3)
