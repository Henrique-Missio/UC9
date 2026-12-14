"""Itens do banco como objetos do domínio (A05). Valores sempre por parâmetro, nunca colados no SQL."""
from kits.modelo import ItemKit, Kit
from kits.regras import QuantidadeInvalida
import mysql.connector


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

        kit = Kit(nome_kit)
        for _, nome_item, quantidade in itens_rows:
            kit.adicionar(nome_item, int(quantidade))
        return kit
    finally:
        cursor.close()
        

class KitComItens(Exception):
    """O kit ainda tem itens, e o banco recusou a remoção."""
    

def _validar_inteiro_positivo(valor, mensagem="Quantidade deve ser um inteiro positivo."):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise QuantidadeInvalida(mensagem)

def retirar(con, item_id, quantidade):
    # Recuse quantidade que não seja inteiro positivo (QuantidadeInvalida).
    # Desconte NO BANCO, num UPDATE só, e só se houver saldo. Não leia o saldo para subtrair no Python.
    # Nenhuma linha mudou: item inexistente (LookupError) ou saldo insuficiente (QuantidadeInvalida).
    # Devolva o saldo novo.
    _validar_inteiro_positivo(quantidade)

    cursor = con.cursor()
    try:
        cursor.execute(
            """
            UPDATE item
               SET quantidade = quantidade - %s
             WHERE id = %s
               AND quantidade >= %s
            """,
            (quantidade, item_id, quantidade),
        )

        if cursor.rowcount == 0:
            cursor.execute("SELECT 1 FROM item WHERE id = %s", (item_id,))
            existe = cursor.fetchone() is not None
            if not existe:
                raise LookupError(f"Item com id {item_id} não encontrado.")
            raise QuantidadeInvalida(f"Saldo insuficiente no item {item_id} para retirar {quantidade}.")

        cursor.execute("SELECT quantidade FROM item WHERE id = %s", (item_id,))
        linha = cursor.fetchone()
        if linha is None:
            raise LookupError(f"Item com id {item_id} não encontrado.")

        return int(linha[0])
    finally:
        cursor.close()


def remover_item(con, item_id):
    # Apague pelo id. Nenhuma linha apagada: LookupError.
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM item WHERE id = %s", (item_id,))
        if cursor.rowcount == 0:
            raise LookupError(f"Item com id {item_id} não encontrado.")
    finally:
        cursor.close()


def remover_kit(con, kit_id):
    # Apague pelo id. Se o banco recusar porque o kit tem itens (erro 1451), levante KitComItens.
    # Qualquer outro erro segue como veio. Nenhuma linha apagada: LookupError.
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM kit WHERE id = %s", (kit_id,))
        if cursor.rowcount == 0:
            raise LookupError(f"Kit com id {kit_id} não encontrado.")
        con.commit()
    except mysql.connector.Error as err:
        con.rollback()
        if getattr(err, "errno", None) == 1451:
            raise KitComItens(f"Kit {kit_id} ainda tem itens") from err
        raise
    except Exception:
        con.rollback()
        raise
    finally:
        cursor.close()

# Acrescente ao fim do seu kits/repositorio.py da A09.


def transferir(con, item_id, kit_destino, quantidade):
    """Move unidades de um item para outro kit e registra a movimentação.

    Não grava nem desfaz: rode dentro de em_transacao, para que os passos valham juntos ou nenhum valha.
    Devolve o id do item no kit de destino.
    """
    # 1. Recuse quantidade que não seja inteiro positivo (QuantidadeInvalida).
    # 2. Leia kit, nome e saldo da origem TRAVANDO a linha. Item inexistente: LookupError.
    #    Destino igual à origem: ValueError. Saldo menor que a quantidade: QuantidadeInvalida.
    # 3. Desconte da origem.
    # 4. Procure, travando, o item de mesmo nome no kit de destino: se existe, some nele;
    #    se não existe, crie. Kit de destino inexistente (erro 1452): LookupError.
    # 5. Registre a movimentação: origem, destino e quantidade.
    # Nada de commit, rollback ou CREATE TABLE aqui dentro.
    
    _validar_inteiro_positivo(quantidade)

    cursor = con.cursor()
    try:
        cursor.execute(
            """
            SELECT kit_id, nome, quantidade
              FROM item
             WHERE id = %s
               FOR UPDATE
            """,
            (item_id,),
        )
        origem_row = cursor.fetchone()
        if origem_row is None:
            raise LookupError(
                f"Item de origem com id {item_id} não encontrado.")

        kit_origem = int(origem_row[0])
        nome_item = origem_row[1]
        saldo_origem = int(origem_row[2])

        if kit_destino == kit_origem:
            raise ValueError(
                "Kit de destino não pode ser igual ao kit de origem.")

        if saldo_origem < quantidade:
            raise QuantidadeInvalida(
                f"Saldo insuficiente no item {item_id}: disponível {saldo_origem}, solicitado {quantidade}."
            )
        cursor.execute(
            """
            UPDATE item
               SET quantidade = quantidade - %s
             WHERE id = %s
            """,
            (quantidade, item_id),
        )
        cursor.execute(
            """
            SELECT id, quantidade
              FROM item
             WHERE kit_id = %s AND nome = %s
             ORDER BY id ASC
             LIMIT 1
               FOR UPDATE
            """,
            (kit_destino, nome_item),
        )
        destino_row = cursor.fetchone()

        if destino_row is not None:
            destino_id = int(destino_row[0])
            cursor.execute(
                """
                UPDATE item
                   SET quantidade = quantidade + %s
                 WHERE id = %s
                """,
                (quantidade, destino_id),
            )
        else:
            try:
                cursor.execute(
                    """
                    INSERT INTO item (kit_id, nome, quantidade)
                    VALUES (%s, %s, %s)
                    """,
                    (kit_destino, nome_item, quantidade),
                )
                destino_id = int(cursor.lastrowid)
            except mysql.connector.Error as err:
                if getattr(err, "errno", None) == 1452:
                    raise LookupError(
                        f"Kit de destino com id {kit_destino} não encontrado.") from err
                raise
        cursor.execute(
            """
            INSERT INTO movimentacao (item_origem_id, item_destino_id, quantidade)
            VALUES (%s, %s, %s)
            """,
            (item_id, destino_id, quantidade),
        )

        return destino_id
    finally:
        cursor.close()

# Acrescente ao fim do seu kits/repositorio.py.


def listar_kits(con):
    """Kits para escolher na janela: [(id, nome)], em ordem alfabética."""
    cur = con.cursor()
    try:
        cur.execute("SELECT id, nome FROM kit ORDER BY nome ASC")
        return [(int(linha[0]), linha[1]) for linha in cur.fetchall()]
    finally:
        cur.close()

def listar_itens(con, kit_id):
    """Itens de um kit: [(id, nome, quantidade)], na ordem em que foram cadastrados."""
    cur = con.cursor()
    try:
        cur.execute(
            "SELECT id, nome, quantidade FROM item WHERE kit_id = %s ORDER BY id ASC",
            (kit_id,),
        )
        return [(int(linha[0]), linha[1], int(linha[2])) for linha in cur.fetchall()]
    finally:
        cur.close()