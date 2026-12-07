import random
import unittest

from leitor import PASTA_DADOS, ler_jobs
from pd.intervalos import Job, calcular_p, calcular_p_ingenuo, compativeis, ordenar_por_termino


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


if __name__ == "__main__":
    unittest.main()
