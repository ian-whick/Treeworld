ESTOQUE_BAIXO = 5


def moeda(valor):
    return f"R$ {valor:.2f}".replace(".", ",")


def cortar(texto, tamanho):
    texto = texto or "-"

    if len(texto) <= tamanho:
        return texto

    return texto[: tamanho - 3] + "..."


def mostrar_jogos(jogos, destacar_estoque_baixo=False):
    if not jogos:
        print("Nenhum jogo encontrado.")
        return

    print(
        f"\n{'ID':<4}{'Título':<42}{'Desenvolvedora':<17}{'Categoria':<10}"
        f"{'Plataforma':<16}{'Preço':>11}{'Estoque':>8}"
    )
    print("-" * 108)

    existe_baixo = False

    for id_jogo, titulo, dev, categoria, plataforma, preco, estoque in jogos:
        marca = ""

        if destacar_estoque_baixo and estoque <= ESTOQUE_BAIXO:
            marca = " !"
            existe_baixo = True

        print(
            f"{id_jogo:<4}{cortar(titulo, 40):<42}{cortar(dev, 15):<17}"
            f"{cortar(categoria, 9):<10}{cortar(plataforma, 15):<16}"
            f"{moeda(preco):>11}{estoque:>8}{marca}"
        )

    if existe_baixo:
        print(f"\n! = estoque baixo ({ESTOQUE_BAIXO} unidades ou menos)")

    print()
