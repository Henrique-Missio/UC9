"""Conexão com o banco dos kits."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path


def caminho_banco():
    # Devolva o caminho de kits.db na raiz do projeto, calculado a partir deste arquivo.
    raiz_projeto = Path(__file__).resolve().parent.parent
    return raiz_projeto / "kits.db"


def abrir(caminho):
    # Recuse um caminho que não existe, sem criar arquivo.
    # Abra a conexão, ligue as chaves estrangeiras nela e devolva a conexão.
    caminho_alvo = Path(caminho)
    if not caminho_alvo.exists():
        raise FileNotFoundError(f"Arquivo de banco não encontrado: {caminho_alvo}")

    conexao = sqlite3.connect(caminho_alvo)
    conexao.execute("PRAGMA foreign_keys = ON;")
    return conexao


@contextmanager
def conexao_banco(caminho=None):
    # Use abrir() com o caminho recebido ou com caminho_banco().
    # Terminou bem: grave. Deu erro: desfaça e deixe o erro seguir.
    # Em qualquer caso, feche a conexão.
    destino = caminho_banco() if caminho is None else caminho
    conexao = abrir(destino)
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
