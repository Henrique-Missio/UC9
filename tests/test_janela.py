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
    def abrir(self, kits=KITS, itens=ITENS):
        self.pedidos = []

        def listar_itens(kit_id):
            self.pedidos.append(kit_id)
            return itens.get(kit_id, [])

        janela = JanelaItens(lambda: kits, listar_itens)
        self.addCleanup(fechar, janela)
        janela.update()
        return janela

    def linhas(self, janela):
        return [tuple(janela.lista.item(i, 'values')) for i in janela.lista.get_children()]

    def escolher(self, janela, kit_id):
        rotulo = next(r for r in janela.kit.cget('values') if r.endswith(f'(kit {kit_id})'))
        janela.kit.set(rotulo)
        janela.mostrar()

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

    def test_botao_adicionar_espera_a_a12(self):
        janela = self.abrir()
        self.assertEqual(janela.adicionar.cget('state'), 'disabled')

    # Complete: o status diz '2 itens · 5 unidades' no kit 1 e '1 item · 5 unidades' no kit 2.

    def test_status_mostra_itens_e_unidades_por_kit(self):
        janela = self.abrir()
        self.assertEqual(janela.status.cget('text'), '2 itens · 5 unidades')
        self.escolher(janela, 2)
        self.assertEqual(janela.status.cget('text'), '1 item · 5 unidades')

    # Complete: com a janela em 640x380 e depois em 1100x700, a lista fica bem mais larga e bem mais alta.
    # Dica: janela.geometry(...), janela.update() e lista.winfo_width() / winfo_height().

    def test_lista_cresce_quando_a_janela_cresce(self):
        janela = self.abrir()
        janela.geometry('640x380')
        janela.update()
        largura_menor = janela.lista.winfo_width()
        altura_menor = janela.lista.winfo_height()

        janela.geometry('1100x700')
        janela.update()
        largura_maior = janela.lista.winfo_width()
        altura_maior = janela.lista.winfo_height()

        self.assertGreater(largura_maior, largura_menor + 150)
        self.assertGreater(altura_maior, altura_menor + 150)

    # Complete: sem kits, o status diz Nenhum kit cadastrado., a lista fica vazia e listar_itens nem é chamada.

    def test_janela_sem_kits(self):
        janela = self.abrir(kits=[], itens={})
        self.assertEqual(janela.status.cget('text'), 'Nenhum kit cadastrado.')
        self.assertEqual(janela.lista.get_children(), ())
        self.assertEqual(self.pedidos, [])
