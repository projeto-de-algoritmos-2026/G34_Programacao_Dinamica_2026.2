"""Funções de interface do terminal (menus, cabeçalhos, pausas)."""

LARGURA = 64


def linha(caractere="="):
    print(caractere * LARGURA)


def cabecalho(titulo, subtitulo=None):
    print()
    linha("=")
    print(titulo.center(LARGURA))
    if subtitulo:
        print(subtitulo.center(LARGURA))
    linha("=")


def secao(titulo):
    print(f"\n--- {titulo} ---")


def menu(titulo, opcoes, subtitulo=None, texto_sair="Voltar"):
    """Mostra as opções e devolve a escolhida ("0" = sair/voltar).

    `opcoes` é uma lista de pares (codigo, descricao); None vira uma linha em branco.
    """
    validas = {o[0] for o in opcoes if o}
    while True:
        cabecalho(titulo, subtitulo)
        for opcao in opcoes:
            if opcao is None:
                print()
            else:
                print(f"  {opcao[0]} - {opcao[1]}")
        print(f"\n  0 - {texto_sair}")
        linha("-")
        escolha = input("  Escolha uma opção: ").strip()
        if escolha == "0" or escolha in validas:
            return escolha
        print("  >> Opção inválida! Digite um dos números da lista.")


def pausar():
    input("\n  [Enter] para continuar...")
