"""Testes de kits.regras e do app. Rode da raiz: python -m unittest -v"""
import unittest

import app
from kits.regras import QuantidadeInvalida, ler_quantidade


class LerQuantidade(unittest.TestCase):
    def test_inteiro_positivo_e_aceito(self):
        self.assertEqual(ler_quantidade("2"), 2)

    # TODO: espaços e sinal positivo (" +3 ") também são inteiros válidos.
    # TODO: zero e negativos levantam QuantidadeInvalida.
    # TODO: texto não inteiro ("abc", "3.5") levanta QuantidadeInvalida com __cause__ ValueError.
    # TODO: QuantidadeInvalida é um ValueError.
    # TODO: None está fora do contrato e deve continuar levantando TypeError.

    def test_espacos_e_sinal_positivo_sao_aceitos(self):
        self.assertEqual(ler_quantidade(" +3 "), 3)

    def test_zero_e_negativos_levantam_quantidade_invalida(self):
        for entrada in ("0", "-1", "-10"):
            with self.subTest(entrada=entrada):
                with self.assertRaises(QuantidadeInvalida):
                    ler_quantidade(entrada)

    def test_texto_nao_inteiro_levanta_quantidade_invalida_com_causa_value_error(self):
        for entrada in ("abc", "3.5"):
            with self.subTest(entrada=entrada):
                with self.assertRaises(QuantidadeInvalida) as ctx:
                    ler_quantidade(entrada)
                self.assertIsInstance(ctx.exception.__cause__, ValueError)

    def test_quantidade_invalida_e_value_error(self):
        self.assertTrue(issubclass(QuantidadeInvalida, ValueError))

    def test_none_levanta_type_error(self):
        with self.assertRaises(TypeError):
            ler_quantidade(None)


class App(unittest.TestCase):
    # TODO: descrever("2") devolve "Quantidade pronta: 2".
    # TODO: descrever("abc") começa com "Entrada recusada: 'abc'".
    def test_descrever_quantidade_valida(self):
        self.assertEqual(app.descrever("2"), "Quantidade pronta: 2")

    def test_descrever_entrada_invalida_comeca_com_mensagem_esperada(self):
        resultado = app.descrever("abc")
        self.assertTrue(resultado.startswith(
            "Entrada recusada: Quantidade inválida ('abc'): informe um número inteiro."))


if __name__ == "__main__":
    unittest.main()
