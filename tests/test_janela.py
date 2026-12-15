"""A janela com dados de mentira: roda sem MySQL, mas abre uma janela de verdade por alguns instantes."""
import unittest

from kits.janela import JanelaItens

KITS = [(1, 'Treinamento Redes'), (2, 'Treinamento Suporte')]
ITENS = {1: [(1, 'Cabo', 3), (2, 'Notebook', 2)], 2: [(3, 'Cabo', 5)]}


def fechar(janela):
    # O CustomTkinter agenda tarefas com after (o ícone da barra de título, por exemplo).
    # Cancelar antes de destruir evita avisos de "invalid command name" no fim do teste.
    for tarefa in janela.tk.call('after', 'info'):
        janela.after_cancel(tarefa)
    janela.destroy()


class TestJanela(unittest.TestCase):
    def abrir(self, kits=KITS, itens=ITENS, recusa=None):
        self.pedidos = []
        self.entregues = []

        def listar_itens(kit_id):
            self.pedidos.append(kit_id)
            return itens.get(kit_id, [])

        def adicionar(kit_id, item):
            if recusa:
                raise recusa
            self.entregues.append((kit_id, item.nome, item.quantidade))

        janela = JanelaItens(lambda: kits, listar_itens, adicionar)
        self.addCleanup(fechar, janela)
        janela.update()
        return janela

    def linhas(self, janela):
        return [tuple(janela.lista.item(i, 'values')) for i in janela.lista.get_children()]

    def escolher(self, janela, kit_id):
        rotulo = next(r for r in janela.kit.cget('values') if r.endswith(f'(kit {kit_id})'))
        janela.kit.set(rotulo)
        janela.mostrar()

    def preencher(self, janela, nome, quantidade):
        for campo, texto in ((janela.nome, nome), (janela.quantidade, quantidade)):
            campo.delete(0, 'end')
            if texto:
                campo.insert(0, texto)

    def erros(self, janela):
        return janela.erro_nome.cget('text'), janela.erro_quantidade.cget('text')

    # A11: a lista e a grade.

    def test_abre_no_primeiro_kit_com_os_itens_dele(self):
        janela = self.abrir()
        self.assertEqual(janela.kit_atual(), 1)
        self.assertEqual(self.linhas(janela), [('Cabo', '3'), ('Notebook', '2')])

    def test_cada_linha_guarda_o_id_do_item(self):
        janela = self.abrir()
        self.assertEqual(janela.lista.get_children(), ('1', '2'))

    def test_trocar_de_kit_troca_a_lista_sem_repetir(self):
        janela = self.abrir()
        self.escolher(janela, 2)
        self.escolher(janela, 1)
        self.assertEqual(self.linhas(janela), [('Cabo', '3'), ('Notebook', '2')])
        self.assertEqual(self.pedidos, [1, 2, 1])

    def test_status_conta_itens_e_unidades(self):
        janela = self.abrir()
        self.assertEqual(janela.status.cget('text'), '2 itens · 5 unidades')
        self.escolher(janela, 2)
        self.assertEqual(janela.status.cget('text'), '1 item · 5 unidades')

    def test_lista_cresce_com_a_janela(self):
        janela = self.abrir()
        janela.geometry('640x400')
        janela.update()
        largura, altura = janela.lista.winfo_width(), janela.lista.winfo_height()
        janela.geometry('1100x720')
        janela.update()
        self.assertGreater(janela.lista.winfo_width(), largura + 300)
        self.assertGreater(janela.lista.winfo_height(), altura + 200)

    def test_sem_kits_avisa_e_nao_deixa_adicionar(self):
        janela = self.abrir(kits=[])
        self.assertEqual(janela.status.cget('text'), 'Nenhum kit cadastrado.')
        self.assertEqual(self.pedidos, [])
        self.assertEqual(janela.adicionar.cget('state'), 'disabled')

    # A12: eventos e validação.

    def test_abre_sem_erros_e_so_o_clique_valida(self):
        janela = self.abrir()
        self.assertEqual(self.erros(janela), ('', ''))
        janela.adicionar.invoke()
        self.assertNotEqual(self.erros(janela), ('', ''))
        self.assertEqual(self.entregues, [])

    def test_valido_entrega_um_item_do_dominio_e_limpa_o_formulario(self):
        janela = self.abrir()
        self.preencher(janela, '  Alicate ', '4')
        janela.adicionar.invoke()
        self.assertEqual(self.entregues, [(1, 'Alicate', 4)])
        self.assertEqual((janela.nome.get(), janela.quantidade.get()), ('', ''))
        self.assertEqual(janela.aviso.cget('text'), 'Adicionado: Alicate (4).')
        self.assertEqual(self.pedidos, [1, 1])

    def test_quantidade_invalida_mostra_a_mensagem_do_dominio(self):
        janela = self.abrir()
        for texto, mensagem in (
            ('dez', "Quantidade inválida ('dez'): informe um número inteiro."),
            ('0', 'Quantidade inválida (0): a quantidade deve ser maior que zero.'),
            ('2.5', "Quantidade inválida ('2.5'): informe um número inteiro."),
        ):
            with self.subTest(texto):
                self.preencher(janela, 'Alicate', texto)
                janela.adicionar.invoke()
                self.assertEqual(self.erros(janela), ('', mensagem))
        self.assertEqual(self.entregues, [])

    def test_nome_em_branco_e_quantidade_errada_aparecem_juntos(self):
        janela = self.abrir()
        self.preencher(janela, '   ', '-1')
        janela.adicionar.invoke()
        self.assertEqual(self.erros(janela),('O nome deve ser um texto não vazio.', 'Quantidade inválida (-1): a quantidade deve ser maior que zero.',),)
        self.assertEqual(self.entregues, [])

    def test_defeito_de_quem_grava_nao_e_escondido(self):
        janela = self.abrir(recusa=AttributeError("'ItemKit' object has no attribute 'nme'"))
        self.preencher(janela, 'Alicate', '4')
        with self.assertRaises(AttributeError):
            janela.confirmar()

    def test_enter_na_quantidade_confirma_como_o_botao(self):
        janela = self.abrir()
        self.preencher(janela, 'Alicate', '4')
        janela.quantidade.focus_set()
        janela.update()
        janela.quantidade.event_generate('<Return>')
        janela.update()
        self.assertEqual(self.entregues, [(1, 'Alicate', 4)])
        self.assertEqual((janela.nome.get(), janela.quantidade.get()), ('', ''))
        self.assertEqual(janela.aviso.cget('text'), 'Adicionado: Alicate (4).')

    def test_tecla_apaga_erro_apenas_do_campo_editado(self):
        janela = self.abrir()
        self.preencher(janela, '   ', 'dez')
        janela.adicionar.invoke()
        erro_nome_antes, erro_qtd_antes = self.erros(janela)
        self.assertNotEqual(erro_nome_antes, '')
        self.assertNotEqual(erro_qtd_antes, '')

        janela.quantidade.focus_set()
        janela.update()
        janela.quantidade.event_generate('<KeyRelease>', keysym='BackSpace')
        janela.update()

        self.assertEqual(self.erros(janela), (erro_nome_antes, ''))

    def test_recusa_de_quem_grava_mostra_aviso_e_mantem_campos(self):
        janela = self.abrir(recusa=LookupError('kit não encontrado'))
        self.preencher(janela, 'Alicate', '4')
        janela.adicionar.invoke()
        self.assertEqual(janela.aviso.cget('text'), 'Não adicionado: kit não encontrado')
        self.assertEqual(janela.nome.get(), 'Alicate')
        self.assertEqual(janela.quantidade.get(), '4')
        self.assertEqual(self.entregues, [])