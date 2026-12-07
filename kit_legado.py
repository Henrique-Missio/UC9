"""Versão antiga do kit, ainda usada por um relatório. O cliente relatou itens aparecendo no kit errado."""


class Kit:

    def __init__(self, nome):
        self.nome = nome
        self.itens = []

    def adicionar(self, nome, quantidade):
        self.itens.append((nome, quantidade))

    def total(self):
        return sum(quantidade for _, quantidade in self.itens)


if __name__ == "__main__":
    redes = Kit("Redes")
    suporte = Kit("Suporte")
    redes.adicionar("Cabo", 3)
    print("Redes:", redes.total())
    print("Suporte:", suporte.total())
