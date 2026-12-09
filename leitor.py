"""Leitura dos arquivos de exemplo da pasta dados/."""

from pathlib import Path

from pd.intervalos import Job
from pd.mochila import Item

PASTA_DADOS = Path(__file__).parent / "dados"


def _linhas_uteis(caminho):
    """Linhas não vazias, sem comentários (#), já divididas em campos."""
    with open(caminho, encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            linha = linha.split("#", 1)[0].strip()
            if linha:
                yield numero, linha.split()


def _numero(texto):
    """Converte para int quando possível (3 em vez de 3.0), senão para float."""
    try:
        return int(texto)
    except ValueError:
        return float(texto)


def ler_jobs(caminho):
    """Lê jobs no formato `nome s f [v]` (sem valor, v = 1)."""
    jobs = []
    for numero, campos in _linhas_uteis(caminho):
        if len(campos) not in (3, 4):
            raise ValueError(f"{caminho}:{numero}: esperado 'nome inicio termino [valor]'")
        nome, s, f = campos[0], int(campos[1]), int(campos[2])
        v = _numero(campos[3]) if len(campos) == 4 else 1
        jobs.append(Job(nome, s, f, v))
    return jobs


def ler_mochila(caminho):
    """Lê `W <capacidade>` e depois itens no formato `nome peso valor`.

    Devolve (W, itens).
    """
    W, itens = None, []
    for numero, campos in _linhas_uteis(caminho):
        if W is None:
            if len(campos) != 2 or campos[0].upper() != "W":
                raise ValueError(f"{caminho}:{numero}: a primeira linha deve ser 'W <capacidade>'")
            W = int(campos[1])
            continue
        if len(campos) != 3:
            raise ValueError(f"{caminho}:{numero}: esperado 'nome peso valor'")
        itens.append(Item(campos[0], int(campos[1]), _numero(campos[2])))
    if W is None:
        raise ValueError(f"{caminho}: arquivo vazio")
    return W, itens
