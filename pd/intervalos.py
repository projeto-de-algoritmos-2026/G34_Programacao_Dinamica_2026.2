"""6.1 Weighted Interval Scheduling (slides 6 a 17).

Problema (slide 6):
  - O job j começa em s_j, termina em f_j e tem valor v_j.
  - Dois jobs são compatíveis se não se sobrepõem.
  - Objetivo: subconjunto de jobs mutuamente compatíveis com o maior valor total.

Convenção de índices: assim como nos slides, os jobs são numerados de 1 a n
depois de ordenados por término. Em Python, o job j fica em jobs[j - 1], e os
vetores indexados por j (como p) têm a posição 0 reservada (p[0] = 0).
"""

import sys
from collections import Counter
from dataclasses import dataclass, field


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


@dataclass
class Contador:
    """Conta as chamadas recursivas de Compute-Opt.

    `chamadas` é o total; `por_j[k]` diz quantas vezes Compute-Opt(k) foi chamado.
    """

    chamadas: int = 0
    por_j: Counter = field(default_factory=Counter)

    def registrar(self, j):
        self.chamadas += 1
        self.por_j[j] += 1


def compute_opt(jobs, p, j, contador=None):
    """Slide 10: Compute-Opt(j), força bruta.

    Aplica direto a recorrência do slide 9:
        OPT(0) = 0
        OPT(j) = max{ v_j + OPT(p(j)), OPT(j - 1) }
    O caso 1 escolhe o job j e pula os incompatíveis p(j)+1, ..., j-1; o caso 2
    descarta o job j. Nenhum subproblema é guardado, então o mesmo OPT(k) é
    recalculado várias vezes (slide 11): o tempo é exponencial.
    """
    if contador is not None:
        contador.registrar(j)
    if j == 0:
        return 0
    v_j = jobs[j - 1].v
    return max(v_j + compute_opt(jobs, p, p[j], contador), compute_opt(jobs, p, j - 1, contador))


def opt_forca_bruta(jobs):
    """Slide 10 completo: ordena por f_j, calcula p(1..n) e chama Compute-Opt(n).

    Devolve (OPT(n), contador de chamadas).
    """
    jobs = ordenar_por_termino(jobs)
    p = calcular_p(jobs)
    contador = Contador()
    valor = compute_opt(jobs, p, len(jobs), contador)
    return valor, contador


def m_compute_opt(jobs, p, M, j, contador=None):
    """Slide 12: M-Compute-Opt(j), a mesma recorrência com memoização.

    M é o vetor global do slide: M[0] = 0 e M[j] = None ("empty") até OPT(j)
    ser calculado. Na primeira chamada para um j, ela faz duas chamadas
    recursivas e guarda o resultado; nas demais, só lê M[j].

    Obs.: o slide escreve w_j, mas é o valor v_j do job (slides 6 e 9).
    """
    if contador is not None:
        contador.registrar(j)
    if M[j] is None:
        v_j = jobs[j - 1].v
        M[j] = max(v_j + m_compute_opt(jobs, p, M, p[j], contador), m_compute_opt(jobs, p, M, j - 1, contador))
    return M[j]


def opt_memoizado(jobs):
    """Slide 12 completo: ordena, calcula p, inicializa M e chama M-Compute-Opt(n).

    Análise do slide 13: cada M-Compute-Opt(j) com j >= 1 faz duas chamadas só
    na primeira vez, então o total é no máximo 2n + 1 chamadas de custo O(1),
    ou seja, O(n) depois da ordenação.

    A recursão chega a profundidade n (cadeia j, j-1, ..., 0), por isso o limite
    de recursão do Python é aumentado durante a chamada.

    Devolve (OPT(n), M, contador de chamadas).
    """
    jobs = ordenar_por_termino(jobs)
    p = calcular_p(jobs)
    n = len(jobs)
    M = [0] + [None] * n
    contador = Contador()
    limite_anterior = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limite_anterior, 2 * n + 100))
    try:
        valor = m_compute_opt(jobs, p, M, n, contador)
    finally:
        sys.setrecursionlimit(limite_anterior)
    return valor, M, contador


def iterative_compute_opt(jobs, p):
    """Slide 17: Iterative-Compute-Opt, a versão bottom-up.

    Desenrola a recursão: como p(j) < j, M[p(j)] e M[j-1] já estão prontos
    quando M[j] é calculado. Custo O(n) depois da ordenação, sem recursão.
    """
    n = len(jobs)
    M = [0] * (n + 1)
    for j in range(1, n + 1):
        M[j] = max(jobs[j - 1].v + M[p[j]], M[j - 1])
    return M


def find_solution(jobs, p, M):
    """Slide 16: Find-Solution(n), pós-processamento que recupera os jobs.

    O job j entra na solução se v_j + M[p(j)] > M[j-1]; nesse caso o próximo
    é p(j), senão j-1. O slide é recursivo de cauda, então aqui ele vira um
    laço (mesmas comparações, no máximo n passos, O(n)).
    Devolve os índices escolhidos em ordem crescente.
    """
    escolhidos = []
    j = len(jobs)
    while j > 0:
        if jobs[j - 1].v + M[p[j]] > M[j - 1]:
            escolhidos.append(j)
            j = p[j]
        else:
            j = j - 1
    return escolhidos[::-1]


@dataclass
class Roteiro:
    """Resultado completo do Weighted Interval Scheduling."""

    jobs: list  # ordenados por término: o job j é jobs[j - 1]
    p: list
    M: list
    escolhidos: list  # índices j da solução, em ordem crescente

    @property
    def valor(self):
        return self.M[-1]


def montar_roteiro(jobs):
    """Slides 8, 16 e 17: ordena, calcula p, preenche M (bottom-up) e acha a solução."""
    jobs = ordenar_por_termino(jobs)
    p = calcular_p(jobs)
    M = iterative_compute_opt(jobs, p)
    return Roteiro(jobs, p, M, find_solution(jobs, p, M))


def guloso_por_termino(jobs):
    """Slide 7: o guloso do Interval Scheduling sem pesos (menor término primeiro).

    É ótimo quando todos os pesos são 1, mas falha com pesos: serve de
    contraexemplo na tela. Devolve os jobs escolhidos.
    """
    escolhidos = []
    for job in ordenar_por_termino(jobs):
        if not escolhidos or escolhidos[-1].f <= job.s:
            escolhidos.append(job)
    return escolhidos


def instancia_em_camadas(n):
    """Slide 11: família de instâncias "em camadas", com p(1) = 0 e p(j) = j - 2.

    O job j ocupa [2(j-1), 2(j-1) + 3): ele se sobrepõe ao job j-1, mas começa
    depois do término do job j-2. Todos os valores são 1.
    """
    return [Job(str(j), 2 * (j - 1), 2 * (j - 1) + 3) for j in range(1, n + 1)]
