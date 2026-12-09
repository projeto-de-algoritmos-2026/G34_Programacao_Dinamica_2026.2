"""Tela "Roteiro do dia": 6.1 Weighted Interval Scheduling (slides 6 a 17)."""

from leitor import PASTA_DADOS, ler_jobs
from pd.intervalos import (
    guloso_por_termino,
    instancia_em_camadas,
    montar_roteiro,
    opt_forca_bruta,
    opt_memoizado,
)
from telas import ui

TITULO = "ROTEIRO DO DIA"
SUBTITULO = "6.1 Weighted Interval Scheduling"
LARGURA_LINHA_DO_TEMPO = 40


def _nome(job):
    return job.nome.replace("_", " ")


def _linha_do_tempo(roteiro):
    """Desenha cada job como uma barra; os escolhidos ficam cheios (█)."""
    inicio = min(job.s for job in roteiro.jobs)
    fim = max(job.f for job in roteiro.jobs)
    escala = LARGURA_LINHA_DO_TEMPO / (fim - inicio)
    escolhidos = set(roteiro.escolhidos)
    largura_nome = min(24, max(len(_nome(job)) for job in roteiro.jobs))

    for j, job in enumerate(roteiro.jobs, start=1):
        a = round((job.s - inicio) * escala)
        b = max(a + 1, round((job.f - inicio) * escala))
        barra = " " * a + ("█" if j in escolhidos else "░") * (b - a)
        print(f"  {_nome(job)[:largura_nome]:<{largura_nome}} │{barra}")
    eixo = f"{inicio}".ljust(LARGURA_LINHA_DO_TEMPO) + f"{fim}"
    print(f"  {'':<{largura_nome}} └{'─' * LARGURA_LINHA_DO_TEMPO}")
    print(f"  {'':<{largura_nome}}  {eixo}")


def mostrar_roteiro(jobs):
    roteiro = montar_roteiro(jobs)
    if not roteiro.jobs:
        print("\n  Nenhuma atividade no arquivo.")
        return
    escolhidos = set(roteiro.escolhidos)
    largura_nome = min(24, max(len(_nome(job)) for job in roteiro.jobs))

    ui.secao("Atividades ordenadas por término (slide 8)")
    print(f"  {'j':>3}  {'atividade':<{largura_nome}} {'s':>3} {'f':>3} {'v':>5} {'p(j)':>5} {'M[j]':>6}")
    for j, job in enumerate(roteiro.jobs, start=1):
        marca = " ✓" if j in escolhidos else ""
        print(
            f"  {j:>3}  {_nome(job)[:largura_nome]:<{largura_nome}} {job.s:>3} {job.f:>3} "
            f"{job.v:>5g} {roteiro.p[j]:>5} {roteiro.M[j]:>6g}{marca}"
        )
    print("\n  M[j] = max(v_j + M[p(j)], M[j-1])  (Iterative-Compute-Opt, slide 17)")

    ui.secao("Linha do tempo (█ = escolhida)")
    _linha_do_tempo(roteiro)

    ui.secao("Roteiro escolhido (Find-Solution, slide 16)")
    for j in roteiro.escolhidos:
        job = roteiro.jobs[j - 1]
        print(f"  {job.s:>3} → {job.f:<3}  {_nome(job):<26} valor {job.v:g}")
    print(f"\n  Valor total: OPT(n) = M[{len(roteiro.jobs)}] = {roteiro.valor:g}")

    guloso = guloso_por_termino(jobs)
    valor_guloso = sum(job.v for job in guloso)
    print(f"  Guloso por menor término (slide 7) faria: {valor_guloso:g}")


def comparar_guloso():
    jobs = ler_jobs(PASTA_DADOS / "intervalos_guloso.txt")
    print("\n  Slide 7: o guloso do Interval Scheduling (menor término primeiro)")
    print("  é ótimo quando todos os pesos são 1, mas pode falhar feio com pesos.")
    mostrar_roteiro(jobs)
    print("\n  O guloso pega 'a' (termina antes) e perde 'b', que vale 999.")


def comparar_chamadas():
    ui.secao("Instâncias em camadas do slide 11: p(1) = 0, p(j) = j - 2")
    print(f"  {'n':>4} {'Compute-Opt':>14} {'M-Compute-Opt':>15}")
    for n in range(5, 26, 5):
        _, bruta = opt_forca_bruta(instancia_em_camadas(n))
        _, _, memo = opt_memoizado(instancia_em_camadas(n))
        print(f"  {n:>4} {bruta.chamadas:>14,} {memo.chamadas:>15,}".replace(",", "."))
    print("\n  Força bruta (slide 10): T(n) = 1 + T(n-1) + T(n-2), cresce como Fibonacci.")
    print("  Memoização (slides 12 e 13): no máximo 2n + 1 chamadas, O(n).")

    _, bruta = opt_forca_bruta(instancia_em_camadas(5))
    contagem = ", ".join(f"OPT({k}): {bruta.por_j[k]}x" for k in range(5, 0, -1))
    print(f"\n  Árvore do slide 11 (n = 5): {contagem}")


def carregar_arquivo():
    caminho = input("\n  Caminho do arquivo (nome inicio termino valor): ").strip()
    if not caminho:
        return
    try:
        jobs = ler_jobs(caminho)
    except (OSError, ValueError) as erro:
        print(f"  >> Não foi possível ler o arquivo: {erro}")
        return
    mostrar_roteiro(jobs)


def tela():
    opcoes = [
        ("1", "Planejar um sábado em Lisboa"),
        ("2", "Exemplo dos slides 6 e 8 (todos os pesos = 1)"),
        ("3", "Por que não usar o guloso? (slide 7)"),
        ("4", "Força bruta x memoização (slides 10 a 13)"),
        ("5", "Carregar outro arquivo"),
    ]
    while True:
        escolha = ui.menu(TITULO, opcoes, subtitulo=SUBTITULO)
        if escolha == "0":
            return
        ui.cabecalho(TITULO, SUBTITULO)
        if escolha == "1":
            mostrar_roteiro(ler_jobs(PASTA_DADOS / "roteiro_lisboa.txt"))
        elif escolha == "2":
            mostrar_roteiro(ler_jobs(PASTA_DADOS / "intervalos_slides.txt"))
        elif escolha == "3":
            comparar_guloso()
        elif escolha == "4":
            comparar_chamadas()
        elif escolha == "5":
            carregar_arquivo()
        ui.pausar()
