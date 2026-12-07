"""Testes do modelo em objetos. Rode da raiz: python -m unittest -v"""
import unittest

import kit_legado
from kits.modelo import ItemKit, Kit
from kits.regras import QuantidadeInvalida


class ItemKitTests(unittest.TestCase):
    def test_criacao_e_retirada(self):
        item = ItemKit("Notebook", 2)
        self.assertEqual(item.retirar(1), 1)
        self.assertEqual(item.quantidade, 1)

    # TODO: retirar tudo deixa 0 (limite).
    # TODO: nome vazio, quantidade 0, negativa e True são recusados.
    # TODO: retirada inválida (0, -1, acima do disponível) não altera a quantidade.
    # TODO: item.quantidade = 10 levanta AttributeError.
    # TODO: repr(ItemKit("Cabo", 3)) == "ItemKit('Cabo', 3)".

    def test_retirar_tudo_deixa_zero(self):
        item = ItemKit("Cabo", 3)
        self.assertEqual(item.retirar(3), 0)
        self.assertEqual(item.quantidade, 0)

    def test_nome_vazio_e_quantidades_invalidas_sao_recusados(self):
        for nome in ("", "   "):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    ItemKit(nome, 1)

        for qtd in (0, -1, True, False):
            with self.subTest(qtd=qtd):
                with self.assertRaises(QuantidadeInvalida):
                    ItemKit("Cabo", qtd)

    def test_retirada_invalida_nao_altera_quantidade(self):
        item = ItemKit("Notebook", 2)
        for invalida in (0, -1, 3, True):
            with self.subTest(invalida=invalida):
                with self.assertRaises(QuantidadeInvalida):
                    item.retirar(invalida)
                self.assertEqual(item.quantidade, 2)

    def test_quantidade_nao_pode_ser_atribuida_diretamente(self):
        item = ItemKit("Notebook", 2)
        with self.assertRaises(AttributeError):
            item.quantidade = 10

    def test_repr_item_kit(self):
        item = ItemKit("Cabo", 3)
        self.assertEqual(repr(item), "ItemKit('Cabo', 3)")

class KitTests(unittest.TestCase):
    # TODO: adicionar devolve o mesmo objeto guardado em kit.itens.
    # TODO: dois kits não compartilham itens.
    # TODO: kit.itens não permite append por fora.
    
    def test_adicionar_devolve_mesmo_objeto_guardado_em_itens(self):
        kit = Kit("Kit A")
        item = kit.adicionar("Cabo", 3)
        self.assertIsInstance(item, ItemKit)
        self.assertIs(item, kit.itens[0])
        self.assertEqual(kit.total(), 3)

    def test_dois_kits_nao_compartilham_itens(self):
        kit_a = Kit("Kit A")
        kit_b = Kit("Kit B")

        item_a = kit_a.adicionar("Cabo", 3)
        kit_b.adicionar("Notebook", 2)
        item_a.retirar(1)

        self.assertEqual(len(kit_a.itens), 1)
        self.assertEqual(kit_a.itens[0].quantidade, 2)
        self.assertEqual(kit_a.total(), 2)

        self.assertEqual(len(kit_b.itens), 1)
        self.assertEqual(kit_b.itens[0].nome, "Notebook")
        self.assertEqual(kit_b.itens[0].quantidade, 2)
        self.assertEqual(kit_b.total(), 2)

    def test_kit_itens_nao_permite_append_por_fora(self):
        kit = Kit("Kit A")
        with self.assertRaises(AttributeError):
            kit.itens.append(ItemKit("Cabo", 1))


class Regressao(unittest.TestCase):
    # TODO: com kit_legado.Kit, um item adicionado a Redes não pode aparecer em Suporte.

    def test_item_de_redes_nao_aparece_em_suporte_no_kit_legado(self):
        redes = kit_legado.Kit("Redes")
        suporte = kit_legado.Kit("Suporte")

        redes.adicionar("Switch", 1)

        self.assertNotIn("Switch", str(suporte.itens))


if __name__ == "__main__":
    unittest.main()
