"""Prova que uma falha no meio do bloco não deixa o lote pela metade."""
import sqlite3

from kits.banco import conexao_banco

def contar_itens():
    # Conte os itens em uma conexão própria.
    with conexao_banco() as con:
        return con.execute("SELECT count(*) FROM item").fetchone()[0]


def main():
    # 1. Mostre "Itens antes: N".
    
    antes = contar_itens()
    print(f"Itens antes: {antes}")
    
    # 2. Em UM bloco: insira um item válido no kit 1 e depois um item no kit 99.
    # 3. Capture só o erro de integridade e mostre "Recusado: ...".
    
    try:
        with conexao_banco() as con:
            con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Adaptador', 1)")
            con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (99, 'Invalido', 1)")
    except sqlite3.IntegrityError as erro:
        print(f"Recusado: {erro}")
        
    # 4. Mostre "Itens depois: N", contado de novo.
    
    depois = contar_itens()
    print(f"Itens depois: {depois}")

if __name__ == '__main__':
    main()
