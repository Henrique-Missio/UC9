"""Apresentação: mostra o resultado; a regra fica em kits.regras."""
from kits.regras import ler_quantidade, QuantidadeInvalida


def descrever(texto):
    try:
        quantidade = ler_quantidade(texto)
        return f"Quantidade pronta: {quantidade}"
    except QuantidadeInvalida as erro:
        return f"Entrada recusada: {erro}"


if __name__ == "__main__":
    for texto in ["2", "0", "-1", "abc", "3.5"]:
        print(repr(texto), "=>", descrever(texto))
