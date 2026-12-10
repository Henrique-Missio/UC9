"""Testes do módulo de conexão: cada teste usa um banco novo, criado pelos scripts da A06."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import mysql.connector

from kits.banco import caminho_config, conexao_banco, ler_config
from tests.test_repositorio import TESTE, comandos

RAIZ = Path(__file__).resolve().parent.parent


class TestBanco(unittest.TestCase):
    def setUp(self):
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            for script in ('esquema.sql', 'dados.sql'):
                for comando in comandos(script):
                    cur.execute(comando)

    def contar_itens(self):
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            cur.execute('SELECT COUNT(*) FROM item')
            return cur.fetchone()[0]

    def test_caminho_config_padrao_fica_na_raiz_do_projeto(self):
        self.assertEqual(caminho_config(), RAIZ / 'banco.ini')

    def test_ler_config_recusa_arquivo_inexistente_com_orientacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            inexistente = Path(pasta) / 'nao_existe.ini'
            with self.assertRaises(FileNotFoundError) as ctx:
                ler_config(caminho=inexistente)
            self.assertIn('banco.ini', str(ctx.exception))

    def test_ler_config_le_valores_e_converte_porta(self):
        with tempfile.TemporaryDirectory() as pasta:
            arq = Path(pasta) / 'banco_teste.ini'
            arq.write_text(
                '[mysql]\n'
                'host = 127.0.0.1\n'
                'port = 3307\n'
                'user = usuario_teste\n'
                'password = senha_teste\n'
                'database = kits_teste\n',
                encoding='utf-8',
            )
            cfg = ler_config(caminho=arq)
            self.assertEqual(
                cfg,
                {
                    'host': '127.0.0.1',
                    'port': 3307,
                    'user': 'usuario_teste',
                    'password': 'senha_teste',
                    'database': 'kits_teste',
                },
            )
            self.assertIsInstance(cfg['port'], int)

    def test_bloco_grava_quando_termina_bem(self):
        antes = self.contar_itens()
        with conexao_banco(TESTE) as con:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO item (kit_id, nome, quantidade) VALUES (%s, %s, %s)", (1, 'Mouse', 2))
        self.assertEqual(self.contar_itens(), antes + 1)

    def test_erro_no_meio_do_bloco_desfaz_insert_anterior(self):
        antes = self.contar_itens()
        with self.assertRaises(mysql.connector.IntegrityError):
            with conexao_banco(TESTE) as con:
                cur = con.cursor()
                cur.execute(
                    "INSERT INTO item (kit_id, nome, quantidade) VALUES (%s, %s, %s)", (1, 'Teclado', 1))
                cur.execute(
                    "INSERT INTO item (kit_id, nome, quantidade) VALUES (%s, %s, %s)", (99999, 'Invalido', 1))
        self.assertEqual(self.contar_itens(), antes)

    def test_conexao_fica_fechada_apos_erro_no_bloco(self):
        conexao_capturada = None
        with self.assertRaises(mysql.connector.IntegrityError):
            with conexao_banco(TESTE) as con:
                conexao_capturada = con
                cur = con.cursor()
                cur.execute(
                    "INSERT INTO item (kit_id, nome, quantidade) VALUES (%s, %s, %s)", (99999, 'Invalido', 1))

        self.assertIsNotNone(conexao_capturada)
        self.assertFalse(conexao_capturada.is_connected())

    def test_conexao_banco_sem_config_usa_ler_config(self):
        with patch('kits.banco.ler_config', return_value=TESTE) as mock_ler:
            with conexao_banco() as con:
                cur = con.cursor()
                cur.execute('SELECT 1')
                self.assertEqual(cur.fetchone(), (1,))
            mock_ler.assert_called_once_with()