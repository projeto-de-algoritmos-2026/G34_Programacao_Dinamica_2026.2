"""6.1 Weighted Interval Scheduling (slides 6 a 17).

Problema (slide 6):
  - O job j começa em s_j, termina em f_j e tem valor v_j.
  - Dois jobs são compatíveis se não se sobrepõem.
  - Objetivo: subconjunto de jobs mutuamente compatíveis com o maior valor total.

Convenção de índices: assim como nos slides, os jobs são numerados de 1 a n
depois de ordenados por término. Em Python, o job j fica em jobs[j - 1], e os
vetores indexados por j (como p) têm a posição 0 reservada (p[0] = 0).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    nome: str
    s: int  # início
    f: int  # término
    v: float = 1  # valor (peso)

    def __post_init__(self):
        if self.s >= self.f:
            raise ValueError(f"Job {self.nome}: início ({self.s}) deve ser menor que o término ({self.f})")


def compativeis(i, j):
    """Slide 6: dois jobs são compatíveis se não se sobrepõem.

    Um job pode começar exatamente quando o outro termina.
    """
    return i.f <= j.s or j.f <= i.s


def ordenar_por_termino(jobs):
    """Slide 8 (Notação): rotula os jobs por término, f_1 <= f_2 <= ... <= f_n."""
    return sorted(jobs, key=lambda job: job.f)


def calcular_p(jobs):
    """Slide 8 (Def.): p(j) = maior índice i < j tal que o job i é compatível com j.

    `jobs` precisa estar ordenado por término. Devolve p com p[0] = 0 e p[j]
    para j = 1..n (p[j] = 0 quando nenhum job anterior é compatível).

    Como f_1 <= ... <= f_{j-1}, os jobs compatíveis com j (f_i <= s_j) formam
    um prefixo: p(j) é o tamanho desse prefixo, achado por busca binária.
    Custo: O(log n) por job, O(n log n) no total.
    """
    n = len(jobs)
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        s_j = jobs[j - 1].s
        # busca binária pelo maior i em [0, j-1] com f_i <= s_j
        baixo, alto = 0, j - 1
        while baixo < alto:
            meio = (baixo + alto + 1) // 2
            if jobs[meio - 1].f <= s_j:
                baixo = meio
            else:
                alto = meio - 1
        p[j] = baixo
    return p


def calcular_p_ingenuo(jobs):
    """Mesma definição do slide 8 aplicada literalmente, em O(n²).

    Usada nos testes para validar a versão com busca binária.
    """
    n = len(jobs)
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j - 1, 0, -1):
            if compativeis(jobs[i - 1], jobs[j - 1]):
                p[j] = i
                break
    return p
