"""Tela "Arrumar a mochila": 6.4 Knapsack (slides 28 a 35)."""

from leitor import PASTA_DADOS, ler_mochila
from pd.mochila import arrumar_mochila, guloso_por_razao, knapsack_espaco_linear, knapsack_recursivo
from telas import ui

TITULO = "ARRUMAR A MOCHILA"
SUBTITULO = "6.4 Knapsack"
MAIOR_W_PARA_TABELA = 20


def _nome(item):
    return item.nome.replace("_", " ")


def _peso_em_unidades(w):
    return f"{w}"


def _peso_em_kg(w):
    """Na mala da viagem os pesos estão em centenas de gramas."""
    return f"{w / 10:.1f} kg".replace(".", ",")


def _caminho_da_solucao(mochila):
    """Células (i, w) visitadas por itens_da_solucao, para destacar na tabela."""
    caminho = set()
    w = mochila.W
    for i in range(len(mochila.itens), 0, -1):
        caminho.add((i, w))
        if mochila.M[i][w] != mochila.M[i - 1][w]:
            w -= mochila.itens[i - 1].w
    caminho.add((0, w))
    return caminho


def _tabela_M(mochila):
    """Tabela M[i, w] no formato do slide 33; * marca o caminho de volta."""
    caminho = _caminho_da_solucao(mochila)
    rotulos = ["∅"] + [f"{{1..{i}}}" if i > 1 else "{1}" for i in range(1, len(mochila.itens) + 1)]
    largura = max(len(r) for r in rotulos)
    print(f"  {'w →':>{largura}} " + "".join(f"{w:>4}" for w in range(mochila.W + 1)))
    for i, rotulo in enumerate(rotulos):
        celulas = "".join(
            f"{mochila.M[i][w]:>3g}{'*' if (i, w) in caminho else ' '}" for w in range(mochila.W + 1)
        )
        print(f"  {rotulo:>{largura}} {celulas}")
    print("\n  * = caminho de volta de M[n, W] até a linha ∅ (slide 35, exercício 1)")


def mostrar_mochila(W, itens, formatar_peso=_peso_em_unidades):
    mochila = arrumar_mochila(itens, W)
    escolhidos = set(mochila.escolhidos)
    largura_nome = max([len(_nome(item)) for item in itens] + [4])

    ui.secao(f"Itens disponíveis (W = {formatar_peso(W)})")
    print(f"  {'i':>3}  {'item':<{largura_nome}} {'peso':>8} {'valor':>6} {'v/w':>6}")
    for i, item in enumerate(itens, start=1):
        marca = " ✓" if i in escolhidos else ""
        print(
            f"  {i:>3}  {_nome(item):<{largura_nome}} {formatar_peso(item.w):>8} "
            f"{item.v:>6g} {item.v / item.w:>6.2f}{marca}"
        )

    if W <= MAIOR_W_PARA_TABELA and len(itens) <= 12:
        ui.secao("Tabela M[i, w] = OPT(i, w) (slides 32 e 33)")
        _tabela_M(mochila)

    ui.secao("Mochila ótima")
    for i in mochila.escolhidos:
        item = itens[i - 1]
        print(f"  {i:>3}  {_nome(item):<{largura_nome}} {formatar_peso(item.w):>8}  valor {item.v:g}")
    print(f"\n  Itens: {{{', '.join(map(str, mochila.escolhidos))}}}")
    print(f"  Valor: M[{len(itens)}, {W}] = {mochila.valor:g}")
    print(f"  Peso:  {formatar_peso(mochila.peso)} de {formatar_peso(W)}")

    ui.secao("Conferências")
    guloso, valor_guloso = guloso_por_razao(itens, W)
    print(f"  Guloso por v/w (slide 29):           {{{', '.join(map(str, guloso))}}} = {valor_guloso:g}")
    print(f"  Espaço O(W) (slide 35, ex. 2):       M[n, W] = {knapsack_espaco_linear(itens, W):g}")
    print(f"  Versão recursiva (slide 35, ex. 3):  OPT(n, W) = {knapsack_recursivo(itens, W):g}")
    print(f"  Tempo Θ(nW) = Θ({len(itens)} · {W}), pseudo-polinomial (slide 34)")


def arrumar_mala():
    W_padrao, itens = ler_mochila(PASTA_DADOS / "mochila_viagem.txt")
    resposta = input(f"\n  Limite da mala de mão em kg [{W_padrao / 10:g}]: ").strip().replace(",", ".")
    try:
        W = round(float(resposta) * 10) if resposta else W_padrao
    except ValueError:
        print("  >> Valor inválido, usando o padrão.")
        W = W_padrao
    if W < 0:
        print("  >> O limite não pode ser negativo, usando o padrão.")
        W = W_padrao
    mostrar_mochila(W, itens, _peso_em_kg)


def carregar_arquivo():
    caminho = input("\n  Caminho do arquivo (W <capacidade>, depois nome peso valor): ").strip()
    if not caminho:
        return
    try:
        W, itens = ler_mochila(caminho)
    except (OSError, ValueError) as erro:
        print(f"  >> Não foi possível ler o arquivo: {erro}")
        return
    mostrar_mochila(W, itens)


def tela():
    opcoes = [
        ("1", "Arrumar a mala de mão do intercâmbio"),
        ("2", "Exemplo dos slides 28 a 33 (W = 11)"),
        ("3", "Carregar outro arquivo"),
    ]
    while True:
        escolha = ui.menu(TITULO, opcoes, subtitulo=SUBTITULO)
        if escolha == "0":
            return
        ui.cabecalho(TITULO, SUBTITULO)
        if escolha == "1":
            arrumar_mala()
        elif escolha == "2":
            mostrar_mochila(*ler_mochila(PASTA_DADOS / "mochila_slides.txt"))
        elif escolha == "3":
            carregar_arquivo()
        ui.pausar()
