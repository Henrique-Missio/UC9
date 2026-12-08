"""Itens do banco como objetos do domínio (A05). Valores sempre por parâmetro, nunca colados no SQL."""
from kits.modelo import ItemKit, Kit


def inserir_item(con, kit_id, item):
    # item é um ItemKit da A05: ele já validou nome e quantidade.
    # Insira no kit_id com %s para cada valor e devolva o id gerado pelo banco.
    
    sql = """
        INSERT INTO item (kit_id, nome, quantidade)
        VALUES (%s, %s, %s)
    """
    valores = (kit_id, item.nome, item.quantidade)

    cursor = con.cursor()
    try:
        cursor.execute(sql, valores)
        return cursor.lastrowid
    finally:
        cursor.close()


def buscar_itens(con, kit_id, trecho):
    # Devolva [(id, nome, quantidade), ...] dos itens DESTE kit cujo nome contém o trecho,
    # em ordem de id. O trecho vem do usuário: ele vai como valor, nunca dentro do SQL.
    
    sql = """
        SELECT id, nome, quantidade
        FROM item
        WHERE kit_id = %s AND nome LIKE %s
        ORDER BY id ASC
    """
    padrao_busca = f"%{trecho}%"
    valores = (kit_id, padrao_busca)

    cursor = con.cursor()
    try:
        cursor.execute(sql, valores)
        linhas = cursor.fetchall()
        return [(int(row[0]), row[1], int(row[2])) for row in linhas]
    finally:
        cursor.close()


def carregar_kit(con, kit_id):
    # Monte um Kit (A05) com o nome do kit e os seus itens, na ordem de id.
    # Kit que não existe: LookupError.
    
    cursor = con.cursor()
    try:
        cursor.execute("SELECT nome FROM kit WHERE id = %s", (kit_id,))
        kit_row = cursor.fetchone()
        if kit_row is None:
            raise LookupError(f"Kit com id {kit_id} não encontrado.")

        nome_kit = kit_row[0]

        cursor.execute(
            """
            SELECT id, nome, quantidade
            FROM item
            WHERE kit_id = %s
            ORDER BY id ASC
            """,
            (kit_id,),
        )
        itens_rows = cursor.fetchall()

        itens = [
            ItemKit(nome_item, int(quantidade))
            for _, nome_item, quantidade in itens_rows
        ]
        kit = Kit(nome_kit)
        for _, nome_item, quantidade in itens_rows:
            kit.adicionar(nome_item, int(quantidade))
        return kit
    finally:
        cursor.close()