"""Mochilão: planejador de intercâmbio com programação dinâmica."""

from telas import ui

# (código, descrição, seção dos slides)
FUNCIONALIDADES = [
    ("1", "Roteiro do dia", "6.1 Weighted Interval Scheduling"),
    ("2", "Tendência do câmbio", "Maior Subsequência Crescente"),
    ("3", "Arrumar a mochila", "6.4 Knapsack"),
    ("4", "Você quis dizer?", "6.6 Sequence Alignment"),
    ("5", "Câmbio e arbitragem", "6.8 Bellman-Ford"),
]


def em_construcao(descricao, secao):
    ui.cabecalho(descricao, secao)
    print("\n  Em construção.")
    ui.pausar()


def main():
    opcoes = [(codigo, f"{descricao:<22}[{secao}]") for codigo, descricao, secao in FUNCIONALIDADES]
    telas = {codigo: (descricao, secao) for codigo, descricao, secao in FUNCIONALIDADES}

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
        em_construcao(*telas[escolha])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Boa viagem!\n")
