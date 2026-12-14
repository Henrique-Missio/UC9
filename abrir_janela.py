from kits.banco import conexao_banco
from kits.janela import JanelaItens
from kits.repositorio import listar_itens, listar_kits


def fontes(config=None):
    """As duas funções que a janela pede: kits() e itens(kit_id).
    Cada consulta abre e fecha a própria conexão, com conexao_banco(config)."""
    def kits():
        with conexao_banco(config) as con:
            return listar_kits(con)

    def itens(kit_id):
        with conexao_banco(config) as con:
            return listar_itens(con, kit_id)

    return kits, itens


if __name__ == '__main__':
    JanelaItens(*fontes()).mainloop()