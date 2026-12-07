"""Modelo do domínio de kits em objetos."""
from kits.regras import QuantidadeInvalida


def _validar_nome(nome):
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O nome deve ser um texto não vazio.")
    return nome.strip()


def _validar_inteiro_positivo(quantidade):
    if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
        raise QuantidadeInvalida(f"Quantidade inválida ({quantidade!r}): informe um inteiro positivo.")
    return quantidade

class ItemKit:
    def __init__(self, nome, quantidade):
        # TODO: nome precisa ser texto não vazio (ValueError).
        # TODO: quantidade precisa ser int positivo; bool não conta (QuantidadeInvalida).
        self.nome = _validar_nome(nome)
        self._quantidade = _validar_inteiro_positivo(quantidade)

    @property
    def quantidade(self):
        return self._quantidade

    def retirar(self, quantidade):
        # TODO: validar a retirada; recusar acima do disponível SEM alterar o estado;
        #       subtrair e devolver o restante.
        qtd = _validar_inteiro_positivo(quantidade)
        if qtd > self._quantidade:
            raise QuantidadeInvalida(f"Quantidade solicitada ({qtd}) maior que o disponível ({self._quantidade}).")
        self._quantidade -= qtd
        return self._quantidade

    def __repr__(self):
        # TODO: devolver algo como ItemKit('Cabo', 3).
        return f"ItemKit({self.nome!r}, {self._quantidade!r})"


class Kit:
    def __init__(self, nome):
        self.nome = _validar_nome(nome)
        self._itens = []

    @property
    def itens(self):
        # TODO: devolver os itens de um jeito que não permita alterar a lista por fora.
        return tuple(self._itens)

    def adicionar(self, nome, quantidade):
        # TODO: criar um ItemKit, guardar e devolver o mesmo objeto.
        item = ItemKit(nome, quantidade)
        self._itens.append(item)
        return item

    def total(self):
        # TODO: somar as quantidades atuais dos itens deste kit.
        return sum(item.quantidade for item in self._itens)
    
    def __repr__(self):
        return f"Kit({self.nome!r}, itens={len(self._itens)}, total={self.total()})"
