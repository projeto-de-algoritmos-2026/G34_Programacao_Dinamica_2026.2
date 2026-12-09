import random
import unittest
from itertools import combinations

from leitor import PASTA_DADOS, ler_jobs
from pd.intervalos import (
    Job,
    calcular_p,
    calcular_p_ingenuo,
    compativeis,
    find_solution,
    guloso_por_termino,
    instancia_em_camadas,
    iterative_compute_opt,
    montar_roteiro,
    opt_forca_bruta,
    opt_memoizado,
    ordenar_por_termino,
)


def jobs_do_slide():
    """Jobs a..h do slide 6, já ordenados por término (viram os jobs 1..8 do slide 8)."""
    return ordenar_por_termino(ler_jobs(PASTA_DADOS / "intervalos_slides.txt"))


def jobs_aleatorios(n, semente):
    gerador = random.Random(semente)
    jobs = []
    for indice in range(n):
        s = gerador.randint(0, 50)
        jobs.append(Job(f"j{indice}", s, s + gerador.randint(1, 15), gerador.randint(1, 100)))
    return ordenar_por_termino(jobs)


def opt_por_subconjuntos(jobs):
    """Testa todos os 2^n subconjuntos: referência independente da recorrência."""
    melhor = 0
    for tamanho in range(1, len(jobs) + 1):
        for escolha in combinations(jobs, tamanho):
            if all(compativeis(a, b) for a, b in combinations(escolha, 2)):
                melhor = max(melhor, sum(job.v for job in escolha))
    return melhor


def fibonacci(k):
    """F(1) = F(2) = 1."""
    a, b = 0, 1
    for _ in range(k):
        a, b = b, a + b
    return a


class TestOrdenacao(unittest.TestCase):
    def test_slide_8_rotula_por_termino(self):
        nomes = [job.nome for job in jobs_do_slide()]
        self.assertEqual(nomes, ["b", "c", "a", "e", "d", "f", "g", "h"])

    def test_terminos_em_ordem_crescente(self):
        jobs = jobs_aleatorios(200, semente=1)
        self.assertTrue(all(jobs[i].f <= jobs[i + 1].f for i in range(len(jobs) - 1)))


class TestCompatibilidade(unittest.TestCase):
    def test_sobrepostos_nao_sao_compativeis(self):
        self.assertFalse(compativeis(Job("x", 0, 6), Job("y", 1, 4)))

    def test_um_comeca_quando_o_outro_termina(self):
        self.assertTrue(compativeis(Job("x", 3, 8), Job("y", 8, 11)))

    def test_job_invalido(self):
        with self.assertRaises(ValueError):
            Job("x", 5, 5)


class TestP(unittest.TestCase):
    def test_slide_8_exemplos(self):
        p = calcular_p(jobs_do_slide())
        self.assertEqual(p[8], 5)
        self.assertEqual(p[7], 3)
        self.assertEqual(p[2], 0)

    def test_slide_8_vetor_completo(self):
        self.assertEqual(calcular_p(jobs_do_slide()), [0, 0, 0, 0, 1, 0, 2, 3, 5])

    def test_p_menor_que_j(self):
        p = calcular_p(jobs_aleatorios(100, semente=2))
        self.assertTrue(all(0 <= p[j] < j for j in range(1, len(p))))

    def test_busca_binaria_igual_a_definicao(self):
        for semente in range(30):
            jobs = jobs_aleatorios(60, semente)
            self.assertEqual(calcular_p(jobs), calcular_p_ingenuo(jobs), f"semente {semente}")

    def test_sem_jobs(self):
        self.assertEqual(calcular_p([]), [0])


class TestComputeOpt(unittest.TestCase):
    def test_slide_6_com_valores_unitarios(self):
        # Com v_j = 1, OPT é o máximo de jobs compatíveis: por exemplo b, e, h.
        valor, _ = opt_forca_bruta(ler_jobs(PASTA_DADOS / "intervalos_slides.txt"))
        self.assertEqual(valor, 3)

    def test_igual_a_testar_todos_os_subconjuntos(self):
        for semente in range(25):
            jobs = jobs_aleatorios(10, semente)
            valor, _ = opt_forca_bruta(jobs)
            self.assertEqual(valor, opt_por_subconjuntos(jobs), f"semente {semente}")

    def test_job_pesado_vale_mais_que_varios_leves(self):
        jobs = [Job("longo", 0, 10, 10), Job("x", 0, 3, 3), Job("y", 3, 6, 3), Job("z", 6, 9, 3)]
        self.assertEqual(opt_forca_bruta(jobs)[0], 10)

    def test_sem_jobs(self):
        valor, contador = opt_forca_bruta([])
        self.assertEqual(valor, 0)
        self.assertEqual(contador.chamadas, 1)


class TestCamadas(unittest.TestCase):
    def test_slide_11_p(self):
        # p(1) = 0 e p(j) = j - 2
        self.assertEqual(calcular_p(instancia_em_camadas(5)), [0, 0, 0, 1, 2, 3])

    def test_slide_11_arvore(self):
        # Na árvore do slide 11 (n = 5), Compute-Opt(5), (4), (3), (2), (1)
        # aparecem 1, 1, 2, 3 e 5 vezes: a sequência de Fibonacci.
        _, contador = opt_forca_bruta(instancia_em_camadas(5))
        self.assertEqual([contador.por_j[k] for k in (5, 4, 3, 2, 1)], [1, 1, 2, 3, 5])

    def test_chamadas_crescem_como_fibonacci(self):
        # T(0) = 1, T(1) = 3 e T(n) = 1 + T(n-1) + T(n-2), ou seja, T(n) = 2F(n+2) - 1.
        for n in range(21):
            _, contador = opt_forca_bruta(instancia_em_camadas(n))
            self.assertEqual(contador.chamadas, 2 * fibonacci(n + 2) - 1, f"n = {n}")

    def test_opt_escolhe_camadas_alternadas(self):
        for n in range(1, 15):
            self.assertEqual(opt_forca_bruta(instancia_em_camadas(n))[0], (n + 1) // 2)


class TestMemoizacao(unittest.TestCase):
    def test_slide_6_com_valores_unitarios(self):
        valor, M, _ = opt_memoizado(ler_jobs(PASTA_DADOS / "intervalos_slides.txt"))
        self.assertEqual(valor, 3)
        # OPT(j) para os jobs 1..8 = b, c, a, e, d, f, g, h
        self.assertEqual(M, [0, 1, 1, 1, 2, 2, 2, 2, 3])

    def test_igual_a_forca_bruta(self):
        for semente in range(25):
            jobs = jobs_aleatorios(14, semente)
            self.assertEqual(opt_memoizado(jobs)[0], opt_forca_bruta(jobs)[0], f"semente {semente}")

    def test_m_preenchido_e_nao_decrescente(self):
        _, M, _ = opt_memoizado(jobs_aleatorios(80, semente=3))
        self.assertNotIn(None, M)
        self.assertTrue(all(M[j - 1] <= M[j] for j in range(1, len(M))))

    def test_slide_13_no_maximo_2n_mais_1_chamadas(self):
        # Slide 13: cada M-Compute-Opt(j), j >= 1, faz duas chamadas só na
        # primeira vez. Partindo de n, a cadeia n, n-1, ..., 1 calcula todos os
        # M[j], então o total é exatamente 1 + 2n.
        for semente in range(10):
            jobs = jobs_aleatorios(100, semente)
            _, _, contador = opt_memoizado(jobs)
            self.assertLessEqual(contador.chamadas, 2 * len(jobs) + 1)
            self.assertEqual(contador.chamadas, 2 * len(jobs) + 1)

    def test_camadas_deixam_de_ser_exponenciais(self):
        # Força bruta com n = 20: 2F(22) - 1 = 35421 chamadas. Memoizado: 41.
        _, bruta = opt_forca_bruta(instancia_em_camadas(20))
        _, _, memo = opt_memoizado(instancia_em_camadas(20))
        self.assertEqual(bruta.chamadas, 35421)
        self.assertEqual(memo.chamadas, 41)

    def test_n_grande_sem_estourar_a_pilha(self):
        valor, _, _ = opt_memoizado(instancia_em_camadas(5000))
        self.assertEqual(valor, 2500)


class TestBottomUpESolucao(unittest.TestCase):
    def test_slide_17_igual_a_memoizacao(self):
        for semente in range(20):
            jobs = ordenar_por_termino(jobs_aleatorios(60, semente))
            p = calcular_p(jobs)
            _, M_memo, _ = opt_memoizado(jobs)
            self.assertEqual(iterative_compute_opt(jobs, p), M_memo, f"semente {semente}")

    def test_slide_16_exemplo_do_slide(self):
        roteiro = montar_roteiro(ler_jobs(PASTA_DADOS / "intervalos_slides.txt"))
        self.assertEqual(roteiro.escolhidos, [1, 4, 8])  # b, e, h
        self.assertEqual([roteiro.jobs[j - 1].nome for j in roteiro.escolhidos], ["b", "e", "h"])
        self.assertEqual(roteiro.valor, 3)

    def test_slide_16_solucao_compativel_e_otima(self):
        for semente in range(25):
            roteiro = montar_roteiro(jobs_aleatorios(40, semente))
            escolhidos = [roteiro.jobs[j - 1] for j in roteiro.escolhidos]
            self.assertTrue(all(compativeis(a, b) for a, b in combinations(escolhidos, 2)))
            self.assertEqual(sum(job.v for job in escolhidos), roteiro.valor)

    def test_find_solution_em_ordem_crescente(self):
        jobs = ordenar_por_termino(jobs_aleatorios(50, semente=7))
        p = calcular_p(jobs)
        escolhidos = find_solution(jobs, p, iterative_compute_opt(jobs, p))
        self.assertEqual(escolhidos, sorted(escolhidos))

    def test_sem_jobs(self):
        roteiro = montar_roteiro([])
        self.assertEqual((roteiro.valor, roteiro.escolhidos), (0, []))


class TestGuloso(unittest.TestCase):
    def test_slide_7_guloso_falha_com_pesos(self):
        jobs = ler_jobs(PASTA_DADOS / "intervalos_guloso.txt")
        self.assertEqual([job.nome for job in guloso_por_termino(jobs)], ["a"])
        self.assertEqual(montar_roteiro(jobs).valor, 999)

    def test_slide_7_guloso_otimo_com_pesos_unitarios(self):
        for semente in range(20):
            jobs = [Job(job.nome, job.s, job.f) for job in jobs_aleatorios(40, semente)]
            self.assertEqual(len(guloso_por_termino(jobs)), montar_roteiro(jobs).valor)

    def test_roteiro_de_lisboa(self):
        jobs = ler_jobs(PASTA_DADOS / "roteiro_lisboa.txt")
        roteiro = montar_roteiro(jobs)
        self.assertEqual(roteiro.valor, 40)
        self.assertEqual(sum(job.v for job in guloso_por_termino(jobs)), 35)


if __name__ == "__main__":
    unittest.main()
