import unittest
from abrir_janela import anotar, fontes
from kits.banco import conexao_banco
from kits.janela import JanelaItens
from tests.test_janela import fechar
from tests.test_repositorio import TESTE, comandos


class TestFontes(unittest.TestCase):
    def setUp(self):
        # Uma conexão esquecida com a transação aberta segura as tabelas e faria o DROP TABLE do esquema
        # esperar para sempre. Com 5 segundos, o teste falha com o erro 1205 em vez de travar.
        self.gravar('SET SESSION lock_wait_timeout = 5', *[c for script in ('esquema.sql', 'dados.sql') for c in comandos(script)])
        self.kits, self.itens = fontes(TESTE)

    def gravar(self, *sqls):
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            for sql in sqls:
                cur.execute(sql)

    def test_kits_em_ordem_alfabetica(self):
        self.gravar("INSERT INTO kit (nome) VALUES ('Almoxarifado')")
        self.assertEqual([nome for _, nome in self.kits()], ['Almoxarifado', 'Suporte', 'Treinamento Redes'])

    def test_itens_so_do_kit_pedido(self):
        self.assertEqual(self.itens(2), [(3, 'Cabo', 5)])
        self.assertEqual(self.itens(99), [])

    # Complete: leia os itens do kit 1, grave um item novo nele com self.gravar e leia de novo:
    # a segunda leitura precisa mostrar o item novo (é o relato 4 da janela herdada).
    
    def test_consulta_seguinte_ve_item_gravado_por_outra_conexao(self):
        antes = self.itens(1)
        self.assertEqual(antes, [(1, 'Cabo', 3), (2, 'Notebook', 2)])

        self.gravar("INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Alicate', 4)")

        depois = self.itens(1)
        self.assertEqual(depois, [(1, 'Cabo', 3), (2, 'Notebook', 2), (4, 'Alicate', 4)])

    # Complete: uma JanelaItens com self.kits e self.itens abre mostrando os itens do kit 1 do banco.

    def test_janela_abre_mostrando_itens_do_banco(self):
        janela = JanelaItens(self.kits, self.itens, lambda *_a: None)
        self.addCleanup(fechar, janela)
        janela.update()

        self.assertEqual(janela.kit_atual(), 2)
        linhas = [tuple(janela.lista.item(i, 'values')) for i in janela.lista.get_children()]
        self.assertEqual(linhas, [('Cabo', '5')])
        self.assertEqual(janela.status.cget('text'), '1 item · 5 unidades')
        
    def test_janela_mostra_os_itens_do_banco(self):
        janela = JanelaItens(self.kits, self.itens, anotar)
        self.addCleanup(fechar, janela)
        janela.update()