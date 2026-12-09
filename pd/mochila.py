"""6.4 Knapsack Problem (slides 28 a 35).

Problema (slide 28):
  - n itens; o item i tem peso w_i > 0 e valor v_i > 0.
  - A mochila aguenta peso total W.
  - Objetivo: subconjunto de itens de maior valor com peso total <= W.

Convenção de índices: como nos slides, os itens são numerados de 1 a n. Em
Python, o item i fica em itens[i - 1], e a tabela M tem n + 1 linhas
(i = 0..n) e W + 1 colunas (w = 0..W).
"""

import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    nome: str
    w: int  # peso
    v: float  # valor

    def __post_init__(self):
        if self.w <= 0:
            raise ValueError(f"Item {self.nome}: o peso precisa ser positivo")
        if self.v <= 0:
            raise ValueError(f"Item {self.nome}: o valor precisa ser positivo")


def guloso_por_razao(itens, W):
    """Slide 29: guloso que adiciona os itens em ordem decrescente de v_i / w_i.

    Não é ótimo: no exemplo do slide ele escolhe {5, 2, 1} e chega a 35,
    enquanto o ótimo é {3, 4} = 40. Devolve (índices escolhidos, valor).
    """
    ordem = sorted(range(1, len(itens) + 1), key=lambda i: itens[i - 1].v / itens[i - 1].w, reverse=True)
    escolhidos, peso, valor = [], 0, 0
    for i in ordem:
        if peso + itens[i - 1].w <= W:
            escolhidos.append(i)
            peso += itens[i - 1].w
            valor += itens[i - 1].v
    return escolhidos, valor


def knapsack(itens, W):
    """Slide 32: preenche a tabela M[i, w] = OPT(i, w) de baixo para cima.

    Recorrência do slide 31:
        OPT(0, w) = 0
        OPT(i, w) = OPT(i-1, w)                              se w_i > w
        OPT(i, w) = max{ OPT(i-1, w), v_i + OPT(i-1, w - w_i) }  caso contrário

    Correção em relação ao slide 32: o laço interno começa em w = 1, então a
    coluna M[i, 0] nunca é escrita. Aqui a tabela inteira começa zerada, o que
    garante M[i, 0] = 0 para todo i (nenhum item cabe com limite 0).

    Obs.: a tabela do slide 33 traz M[5, 10] = 34, mas o valor correto é
    max(M[4, 10], v_5 + M[4, 3]) = max(29, 28 + 7) = 35 (itens {1, 2, 5}).

    Tempo Θ(nW) (slide 34): pseudo-polinomial. Devolve a tabela M.
    """
    n = len(itens)
    M = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w_i, v_i = itens[i - 1].w, itens[i - 1].v
        for w in range(1, W + 1):
            if w_i > w:
                M[i][w] = M[i - 1][w]
            else:
                M[i][w] = max(M[i - 1][w], v_i + M[i - 1][w - w_i])
    return M


def itens_da_solucao(itens, M, W):
    """Slide 35, exercício 1: recupera os itens a partir da tabela M já preenchida.

    Começa em (n, W). Se M[i, w] = M[i-1, w], o item i não é necessário e
    a busca sobe para (i-1, w); senão o item i entrou e ela vai para
    (i-1, w - w_i). O(n). Devolve os índices em ordem crescente.
    """
    escolhidos = []
    w = W
    for i in range(len(itens), 0, -1):
        if M[i][w] != M[i - 1][w]:
            escolhidos.append(i)
            w -= itens[i - 1].w
    return escolhidos[::-1]


def knapsack_espaco_linear(itens, W):
    """Slide 35, exercício 2: calcula M[n, W] com espaço O(W) em vez de O(nW).

    A linha i só depende da linha i-1. Guardando uma linha só e percorrendo w
    de W até w_i (de trás para frente), M[w - w_i] ainda tem o valor da linha
    i-1 quando é lido. Mesmo tempo Θ(nW), mas sem a tabela não dá para
    recuperar os itens.
    """
    M = [0] * (W + 1)
    for item in itens:
        for w in range(W, item.w - 1, -1):
            M[w] = max(M[w], item.v + M[w - item.w])
    return M[W]


def knapsack_recursivo(itens, W):
    """Slide 35, exercício 3: versão recursiva (com memoização) da recorrência do slide 31.

    Só calcula os pares (i, w) que a recursão realmente visita a partir de
    (n, W). A profundidade é n, então o limite de recursão é ajustado.
    """
    memo = {}

    def opt(i, w):
        if i == 0:
            return 0
        if (i, w) not in memo:
            w_i, v_i = itens[i - 1].w, itens[i - 1].v
            if w_i > w:
                memo[(i, w)] = opt(i - 1, w)
            else:
                memo[(i, w)] = max(opt(i - 1, w), v_i + opt(i - 1, w - w_i))
        return memo[(i, w)]

    limite_anterior = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limite_anterior, 2 * len(itens) + 100))
    try:
        return opt(len(itens), W)
    finally:
        sys.setrecursionlimit(limite_anterior)


@dataclass
class Mochila:
    """Resultado completo do Knapsack."""

    itens: list
    W: int
    M: list
    escolhidos: list  # índices i da solução, em ordem crescente

    @property
    def valor(self):
        return self.M[-1][self.W]

    @property
    def peso(self):
        return sum(self.itens[i - 1].w for i in self.escolhidos)


def arrumar_mochila(itens, W):
    """Slides 32 e 35: preenche M e recupera os itens escolhidos."""
    if W < 0:
        raise ValueError("A capacidade W não pode ser negativa")
    M = knapsack(itens, W)
    return Mochila(list(itens), W, M, itens_da_solucao(itens, M, W))
