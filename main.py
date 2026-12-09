"""Mochilão: planejador de intercâmbio com programação dinâmica."""

from telas import mochila, roteiro, ui

# (código, descrição, seção dos slides, tela)
FUNCIONALIDADES = [
    ("1", "Roteiro do dia", "6.1 Weighted Interval Scheduling", roteiro.tela),
    ("2", "Arrumar a mochila", "6.4 Knapsack", mochila.tela),
]


def main():
    opcoes = [(codigo, f"{descricao:<20}[{secao}]") for codigo, descricao, secao, _ in FUNCIONALIDADES]
    telas = {codigo: tela for codigo, _, _, tela in FUNCIONALIDADES}

    while True:
        escolha = ui.menu(
            "MOCHILÃO",
            opcoes,
            subtitulo="Planejador de intercâmbio com Programação Dinâmica",
            texto_sair="Sair",
        )
        if escolha == "0":
            print("\n  Boa viagem!\n")
            break
        telas[escolha]()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Boa viagem!\n")
