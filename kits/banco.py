"""Conexão com o banco dos kits."""
import configparser
from contextlib import contextmanager
from pathlib import Path

import mysql.connector


def caminho_config():
    # Devolva o banco.ini da raiz do projeto, calculado a partir deste arquivo (como na A07).
    raiz_projeto = Path(__file__).resolve().parent.parent
    return raiz_projeto / "banco.ini"


def ler_config(secao='mysql', caminho=None):
    # Recuse com FileNotFoundError um banco.ini que não existe, dizendo como criar.
    # Leia o arquivo com configparser e devolva um dicionário com
    # host, port (inteiro), user, password e database da seção pedida.
    
    arquivo_config = Path(caminho) if caminho is not None else caminho_config()

    if not arquivo_config.exists():
        raise FileNotFoundError(
            f"Arquivo de configuração não encontrado em '{arquivo_config}'. "
            "Crie o 'banco.ini' copiando 'banco.exemplo.ini' na raiz do projeto "
            "e preenchendo as credenciais do banco (como o usuário 'kits_app' e sua senha)."
        )

    parser = configparser.ConfigParser()
    parser.read(arquivo_config, encoding="utf-8")

    if secao not in parser:
        raise KeyError(f"Seção '{secao}' não encontrada em '{arquivo_config}'.")

    dados = parser[secao]

    return {
        "host": dados.get("host", "localhost"),
        "port": int(dados.get("port", 3306)),
        "user": dados.get("user", "kits_app"),
        "password": dados.get("password", ""),
        "database": dados.get("database", "kits"),
    }


@contextmanager
def conexao_banco(config=None):
    # Conecte com a configuração recebida ou com ler_config().
    # Terminou bem: grave. Deu erro: desfaça e deixe o erro seguir.
    # Em qualquer caso, feche a conexão.
    
    cfg = config if config is not None else ler_config()
    conexao = mysql.connector.connect(
        host=cfg["host"],
        port=int(cfg["port"]),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )

    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
