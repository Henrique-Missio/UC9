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

# Acrescente ao fim do seu kits/banco.py da A08 (mysql.connector e conexao_banco já estão lá).


DEADLOCK = 1213


def em_transacao(operacao, config=None, tentativas=3):
    # Rode operacao(con) dentro de um conexao_banco(config) e devolva o que ela devolver:
    # sem erro, tudo é gravado; com erro, tudo é desfeito.
    # Se o erro for um deadlock (errno DEADLOCK), o banco já desfez a transação inteira:
    # rode a operação inteira de novo, numa conexão nova, até completar `tentativas` vezes.
    # Qualquer outro erro, e o deadlock da última tentativa, seguem como vieram.
    if tentativas < 1:
        raise ValueError("O número de tentativas deve ser pelo menos 1.")

    for tentativa in range(1, tentativas + 1):
        try:
            with conexao_banco(config) as con:
                return operacao(con)
        except mysql.connector.Error as err:
            if getattr(err, "errno", None) == DEADLOCK and tentativa < tentativas:
                continue
            raise