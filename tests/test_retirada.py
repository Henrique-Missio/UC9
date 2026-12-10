"""Testes de retirada e remoção pelo id: cada teste recria as tabelas no kits_teste."""
import threading
import unittest

from kits.banco import conexao_banco
from kits.regras import QuantidadeInvalida
from kits.repositorio import KitComItens, remover_item, remover_kit, retirar
from tests.test_repositorio import TESTE, comandos


class TestRetirada(unittest.TestCase):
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

    def saldo(self, item_id):
        return self.consultar('SELECT quantidade FROM item WHERE id = %s', (item_id,))[0][0]

    def test_retirar_desconta_e_devolve_o_saldo(self):
        with conexao_banco(TESTE) as con:
            self.assertEqual(retirar(con, 1, 1), 2)
        self.assertEqual(self.saldo(1), 2)
        self.assertEqual(self.saldo(3), 5, 'o Cabo do kit 2 não pode mudar')

    def test_retirar_tudo_deixa_zero(self):
        with conexao_banco(TESTE) as con:
            self.assertEqual(retirar(con, 2, 2), 0)
        self.assertEqual(self.saldo(2), 0)

    def test_remover_item_apaga_so_aquela_linha(self):
        with conexao_banco(TESTE) as con:
            remover_item(con, 1)
        self.assertEqual(self.consultar('SELECT id FROM item ORDER BY id'), [(2,), (3,)])

    def test_tres_tecnicos_ao_mesmo_tempo_nao_perdem_retirada(self):
        largada = threading.Barrier(3)
        resultados = []

        def tecnico():
            largada.wait()
            try:
                with conexao_banco(TESTE) as con:
                    retirar(con, 2, 1)
                resultados.append('retirou')
            except QuantidadeInvalida:
                resultados.append('recusado')

        tecnicos = [threading.Thread(target=tecnico) for _ in range(3)]
        for t in tecnicos:
            t.start()
        for t in tecnicos:
            t.join()
        self.assertEqual(sorted(resultados), ['recusado', 'retirou', 'retirou'])
        self.assertEqual(self.saldo(2), 0)

    # Complete: retirar mais que o saldo levanta QuantidadeInvalida, e o saldo continua o mesmo.
    
    def test_retirar_mais_que_o_saldo_recusa_e_mantem_saldo(self):
        saldo_antes = self.saldo(2)
        with self.assertRaises(QuantidadeInvalida):
            with conexao_banco(TESTE) as con:
                retirar(con, 2, saldo_antes + 1)
        self.assertEqual(self.saldo(2), saldo_antes)

    # Complete: retirar e remover_item com um id que não existe levantam LookupError.

    def test_id_inexistente_em_retirar_e_remover_item_levanta_lookup_error(self):
        with self.assertRaises(LookupError):
            with conexao_banco(TESTE) as con:
                retirar(con, 99999, 1)

        with self.assertRaises(LookupError):
            with conexao_banco(TESTE) as con:
                remover_item(con, 99999)

    # Complete: remover_kit de um kit com itens levanta KitComItens e o kit continua no banco;
    # um kit sem itens é removido.

    def test_remover_kit_com_itens_recusa_e_sem_itens_remove(self):
        with self.assertRaises(KitComItens):
            with conexao_banco(TESTE) as con:
                remover_kit(con, 1)
        self.assertEqual(self.consultar('SELECT id FROM kit WHERE id = %s', (1,)), [(1,)])

        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            cur.execute("INSERT INTO kit (nome) VALUES (%s)",('Kit Vazio Teste',))
            kit_vazio_id = cur.lastrowid

        with conexao_banco(TESTE) as con:
            remover_kit(con, kit_vazio_id)
        self.assertEqual(
            self.consultar('SELECT id FROM kit WHERE id = %s',(kit_vazio_id,)),[],)