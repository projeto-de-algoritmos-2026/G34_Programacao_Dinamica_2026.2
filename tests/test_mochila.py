import random
import unittest
from itertools import combinations

from leitor import PASTA_DADOS, ler_mochila
from pd.mochila import (
    Item,
    arrumar_mochila,
    guloso_por_razao,
    itens_da_solucao,
    knapsack,
    knapsack_espaco_linear,
    knapsack_recursivo,
)

# Slide 33, linha por linha (i = 0..5, w = 0..11).
# Correção: o slide mostra M[5, 10] = 34, mas o certo é
# max(M[4, 10], v_5 + M[4, 3]) = max(29, 28 + 7) = 35 (os itens {5, 2, 1} pesam 10).
TABELA_SLIDE_33 = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 1, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7],
    [0, 1, 6, 7, 7, 18, 19, 24, 25, 25, 25, 25],
    [0, 1, 6, 7, 7, 18, 22, 24, 28, 29, 29, 40],
    [0, 1, 6, 7, 7, 18, 22, 28, 29, 34, 35, 40],
]


def exemplo_do_slide():
    return ler_mochila(PASTA_DADOS / "mochila_slides.txt")


def itens_aleatorios(n, semente):
    gerador = random.Random(semente)
    return [Item(f"i{k}", gerador.randint(1, 12), gerador.randint(1, 40)) for k in range(n)]


def opt_por_subconjuntos(itens, W):
    """Testa todos os 2^n subconjuntos: referência independente da recorrência."""
    melhor = 0
    for tamanho in range(1, len(itens) + 1):
        for escolha in combinations(itens, tamanho):
            if sum(item.w for item in escolha) <= W:
                melhor = max(melhor, sum(item.v for item in escolha))
    return melhor


class TestExemploDosSlides(unittest.TestCase):
    def test_leitura(self):
        W, itens = exemplo_do_slide()
        self.assertEqual(W, 11)
        self.assertEqual([(item.w, item.v) for item in itens], [(1, 1), (2, 6), (5, 18), (6, 22), (7, 28)])

    def test_slide_33_tabela_completa(self):
        W, itens = exemplo_do_slide()
        self.assertEqual(knapsack(itens, W), TABELA_SLIDE_33)

    def test_slide_33_solucao(self):
        W, itens = exemplo_do_slide()
        mochila = arrumar_mochila(itens, W)
        self.assertEqual(mochila.valor, 40)
        self.assertEqual(mochila.escolhidos, [3, 4])
        self.assertEqual(mochila.peso, 11)

    def test_slide_29_guloso_nao_e_otimo(self):
        W, itens = exemplo_do_slide()
        escolhidos, valor = guloso_por_razao(itens, W)
        self.assertEqual(escolhidos, [5, 2, 1])
        self.assertEqual(valor, 35)

    def test_slide_33_correcao_de_M_5_10(self):
        W, itens = exemplo_do_slide()
        M = knapsack(itens, W)
        self.assertEqual(M[5][10], 35)
        self.assertEqual(arrumar_mochila(itens, 10).escolhidos, [1, 2, 5])

    def test_slide_35_espaco_linear(self):
        W, itens = exemplo_do_slide()
        self.assertEqual(knapsack_espaco_linear(itens, W), 40)

    def test_slide_35_recursivo(self):
        W, itens = exemplo_do_slide()
        self.assertEqual(knapsack_recursivo(itens, W), 40)


class TestCorrecao(unittest.TestCase):
    def test_coluna_zero_sempre_zero(self):
        # Correção do slide 32: M[i, 0] = 0 para todo i.
        M = knapsack(itens_aleatorios(20, semente=1), 30)
        self.assertTrue(all(linha[0] == 0 for linha in M))

    def test_igual_a_testar_todos_os_subconjuntos(self):
        for semente in range(25):
            itens = itens_aleatorios(10, semente)
            W = random.Random(semente).randint(0, 40)
            esperado = opt_por_subconjuntos(itens, W)
            self.assertEqual(arrumar_mochila(itens, W).valor, esperado, f"semente {semente}")
            self.assertEqual(knapsack_espaco_linear(itens, W), esperado, f"semente {semente}")
            self.assertEqual(knapsack_recursivo(itens, W), esperado, f"semente {semente}")

    def test_solucao_cabe_e_soma_o_valor(self):
        for semente in range(25):
            itens = itens_aleatorios(30, semente)
            mochila = arrumar_mochila(itens, 50)
            self.assertLessEqual(mochila.peso, 50)
            self.assertEqual(sum(itens[i - 1].v for i in mochila.escolhidos), mochila.valor)

    def test_itens_da_solucao_em_ordem(self):
        itens = itens_aleatorios(30, semente=4)
        M = knapsack(itens, 60)
        escolhidos = itens_da_solucao(itens, M, 60)
        self.assertEqual(escolhidos, sorted(escolhidos))

    def test_capacidade_zero(self):
        mochila = arrumar_mochila(itens_aleatorios(5, semente=5), 0)
        self.assertEqual((mochila.valor, mochila.escolhidos), (0, []))

    def test_item_mais_pesado_que_a_mochila(self):
        mochila = arrumar_mochila([Item("piano", 100, 1000), Item("livro", 2, 3)], 10)
        self.assertEqual(mochila.escolhidos, [2])

    def test_sem_itens(self):
        mochila = arrumar_mochila([], 10)
        self.assertEqual((mochila.valor, mochila.escolhidos), (0, []))

    def test_item_invalido(self):
        with self.assertRaises(ValueError):
            Item("x", 0, 5)
        with self.assertRaises(ValueError):
            Item("x", 3, 0)


class TestMalaDaViagem(unittest.TestCase):
    def test_dp_vence_o_guloso(self):
        W, itens = ler_mochila(PASTA_DADOS / "mochila_viagem.txt")
        mochila = arrumar_mochila(itens, W)
        _, valor_guloso = guloso_por_razao(itens, W)
        self.assertEqual(mochila.valor, 57)
        self.assertEqual(valor_guloso, 53)
        self.assertLessEqual(mochila.peso, W)


if __name__ == "__main__":
    unittest.main()
