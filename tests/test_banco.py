"""Testes do módulo de conexão: cada teste usa um banco novo, criado pelos scripts da A06."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from kits.banco import abrir, caminho_banco, conexao_banco

RAIZ = Path(__file__).resolve().parent.parent


class TestBanco(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(pasta.cleanup)
        self.caminho = Path(pasta.name, 'kits.db')
        con = sqlite3.connect(self.caminho)
        for script in ('esquema.sql', 'dados.sql'):
            con.executescript((RAIZ / 'sql' / script).read_text(encoding='utf-8'))
        con.close()

    def contar_itens(self):
        con = sqlite3.connect(self.caminho)
        try:
            return con.execute('SELECT count(*) FROM item').fetchone()[0]
        finally:
            con.close()

    def test_caminho_padrao_fica_na_raiz_do_projeto(self):
        self.assertEqual(caminho_banco(), RAIZ / 'kits.db')

    def test_abrir_liga_as_chaves_estrangeiras(self):
        con = abrir(self.caminho)
        self.addCleanup(con.close)
        self.assertEqual(con.execute('PRAGMA foreign_keys').fetchone(), (1,))

    def test_bloco_grava_quando_termina_bem(self):
        antes = self.contar_itens()
        with conexao_banco(self.caminho) as con:
            con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Mouse', 2)")
        self.assertEqual(self.contar_itens(), antes + 1)

    # Complete: abrir recusa um banco que não existe e não cria o arquivo.
    
    def test_abrir_recusa_banco_inexistente_e_nao_cria_arquivo(self):
        inexistente = self.caminho.parent / 'nao_existe.db'
        with self.assertRaises(FileNotFoundError):
            abrir(inexistente)
        self.assertFalse(inexistente.exists())

    # Complete: um erro no meio do bloco desfaz também o que veio antes dele.
    
    def test_erro_no_meio_do_bloco_desfaz_insert_anterior(self):
        antes = self.contar_itens()
        with self.assertRaises(sqlite3.IntegrityError):
            with conexao_banco(self.caminho) as con:
                con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Teclado', 1)")
                con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (999, 'Invalido', 1)")
        self.assertEqual(self.contar_itens(), antes)

    # Complete: a conexão fica fechada depois do bloco, mesmo com erro.

    def test_conexao_fica_fechada_apos_erro_no_bloco(self):
        conexao_capturada = None
        with self.assertRaises(sqlite3.IntegrityError):
            with conexao_banco(self.caminho) as con:
                conexao_capturada = con
                con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (999, 'Invalido', 1)")

        self.assertIsNotNone(conexao_capturada)
        with self.assertRaises(sqlite3.ProgrammingError):
            conexao_capturada.execute('SELECT 1')
