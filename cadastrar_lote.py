"""Script herdado: cadastra um lote de itens.

Relato do suporte: depois de rodar este script, apareceu no banco um item do kit 99,
que não existe. O esquema da A06 tem REFERENCES e o script liga o PRAGMA.
"""
import sqlite3

from kits.banco import conexao_banco

LOTE = [
    "INSERT INTO item (kit_id, nome, quantidade) VALUES (99, 'Projetor', 1)",
    "INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Mouse', 2)",
]


def contar_itens() -> int:
    with conexao_banco() as con:
        return con.execute("SELECT count(*) FROM item").fetchone()[0]
    

def main() -> None:
    try:
        with conexao_banco() as con:
            for comando in LOTE:
                con.execute(comando)
    except sqlite3.IntegrityError as exc:
        print(f"Lote recusado: {exc}")
        total = contar_itens()
        print(f"Itens no banco: {total}")
        return

    total = contar_itens()
    print(f"Lote gravado. Itens no banco: {total}")


if __name__ == "__main__":
    main()