from kits.banco import conexao_banco
from kits.janela import JanelaItens
from kits.repositorio import listar_itens as listar_itens_banco
from kits.repositorio import listar_kits as listar_kits_banco


def fontes(config=None):
    """As duas funções que a janela pede: kits() e itens(kit_id).
    Cada consulta abre e fecha a própria conexão, com conexao_banco(config)."""
    def kits():
        with conexao_banco(config) as con:
            return listar_kits_banco(con)

    def itens(kit_id):
        with conexao_banco(config) as con:
            return listar_itens_banco(con, kit_id)

    return kits, itens

def anotar(kit_id, item):
    """A12: a janela já valida e entrega um ItemKit; gravar no banco é a A13, que troca esta função."""
    print(f'Para gravar no kit {kit_id}: {item.nome} ({item.quantidade})')

if __name__ == '__main__':
    listar_kits, listar_itens = fontes()
    janela = JanelaItens(listar_kits, listar_itens, anotar)
    janela.mainloop()