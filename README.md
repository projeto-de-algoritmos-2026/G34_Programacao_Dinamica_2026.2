# G34_Programacao_Dinamica_2026.2

Trabalho 4<br>
Conteúdo da Disciplina: Programação Dinâmica<br>

## Alunos
|Matrícula | Aluno |
| -- | -- |
| 21/1063256  |  Victor Hugo Rodrigues Guimarães |
| 21/1063229  |  Pedro Henrique dos Santos Ferreira |

## Sobre
**Mochilão** é um planejador de intercâmbio de terminal. Cada funcionalidade é resolvida
por um algoritmo de **programação dinâmica** do capítulo 6 de *Algorithm Design*
(Kleinberg & Tardos), implementado seguindo a notação e o pseudocódigo dos slides da disciplina:

| Funcionalidade | Problema | Seção dos slides | Complexidade |
| -- | -- | -- | -- |
| Roteiro do dia | Weighted Interval Scheduling | 6.1 | O(n log n) |
| Tendência do câmbio | Maior Subsequência Crescente | — | O(n²) |
| Arrumar a mochila | Knapsack | 6.4 | Θ(nW) |
| "Você quis dizer?" | Sequence Alignment | 6.6 e 6.7 | Θ(mn) |
| Câmbio e arbitragem | Bellman-Ford e ciclos negativos | 6.8 e 6.10 | O(mn) |

## Estrutura

| Pasta / Arquivo | Conteúdo |
| -- | -- |
| `main.py` | Menu principal |
| `pd/` | Algoritmos de programação dinâmica, um módulo por seção dos slides |
| `telas/` | Telas do terminal, uma por funcionalidade |
| `dados/` | Exemplos dos slides e dados da viagem |
| `tests/` | Testes automatizados que reproduzem os exemplos dos slides |

## Screenshots

## Vídeo

## Instalação
Linguagem: Python 3.8+ (apenas biblioteca padrão, nada para instalar).

## Uso
```
python main.py
```
Testes:
```
python -m unittest
```
