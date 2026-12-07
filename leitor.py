"""Leitura dos arquivos de exemplo da pasta dados/."""

from pathlib import Path

from pd.intervalos import Job

PASTA_DADOS = Path(__file__).parent / "dados"


def _linhas_uteis(caminho):
    """Linhas não vazias, sem comentários (#), já divididas em campos."""
    with open(caminho, encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            linha = linha.split("#", 1)[0].strip()
            if linha:
                yield numero, linha.split()


def ler_jobs(caminho):
    """Lê jobs no formato `nome s f [v]` (sem valor, v = 1)."""
    jobs = []
    for numero, campos in _linhas_uteis(caminho):
        if len(campos) not in (3, 4):
            raise ValueError(f"{caminho}:{numero}: esperado 'nome inicio termino [valor]'")
        nome, s, f = campos[0], int(campos[1]), int(campos[2])
        v = float(campos[3]) if len(campos) == 4 else 1
        jobs.append(Job(nome, s, f, v))
    return jobs
