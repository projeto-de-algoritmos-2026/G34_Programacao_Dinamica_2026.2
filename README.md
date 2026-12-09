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

| Funcionalidade | Problema | Slides | Complexidade |
| -- | -- | -- | -- |
| Roteiro do dia | Weighted Interval Scheduling | 6.1 (slides 6 a 17) | O(n log n) |
| Arrumar a mochila | Knapsack | 6.4 (slides 28 a 35) | Θ(nW) |

### Roteiro do dia
Escolhe as atividades de um dia de viagem (cada uma com horário e nota) que não se
sobrepõem e somam a maior nota. A tela mostra a tabela com p(j) e M[j], uma linha do
tempo com as atividades escolhidas e a comparação com o guloso.

- Ordenação por f_j e cálculo de p(j) por busca binária (slide 8)
- `Compute-Opt` por força bruta, com contador de chamadas (slides 9 a 11)
- `M-Compute-Opt` com memoização, no máximo 2n + 1 chamadas (slides 12 e 13)
- `Find-Solution` e `Iterative-Compute-Opt` bottom-up (slides 16 e 17)
- Contraexemplo do guloso por menor término (slide 7)
- Instâncias "em camadas" do slide 11: a força bruta faz 392.835 chamadas com n = 25,
  a memoização faz 51

### Arrumar a mochila
Escolhe os itens da mala de mão que cabem no limite de peso e somam a maior importância.
A tela mostra a tabela M[i, w] no formato do slide 33, com o caminho de volta destacado.

- Tabela bottom-up M[i, w] (slides 31 a 33)
- Itens da solução a partir de M, espaço O(W) e versão recursiva (exercícios do slide 35)
- Contraexemplo do guloso por v/w: {5, 2, 1} = 35 contra {3, 4} = 40 (slide 29)

### Correções em relação aos slides
- **Slide 32:** o laço `for w = 1 to W` nunca escreve M[i, 0]; a tabela começa zerada.
- **Slide 33:** M[5, 10] aparece como 34, mas o certo é max(29, 28 + M[4, 3]) = 35.
- **Slide 12:** o pseudocódigo usa w_j, mas é o valor v_j do job.

## Estrutura

| Pasta / Arquivo | Conteúdo |
| -- | -- |
| `main.py` | Menu principal |
| `pd/intervalos.py` | Weighted Interval Scheduling |
| `pd/mochila.py` | Knapsack |
| `telas/` | Telas do terminal, uma por funcionalidade |
| `leitor.py` | Leitura dos arquivos de `dados/` |
| `dados/` | Exemplos dos slides e dados da viagem |
| `tests/` | Testes automatizados que reproduzem os exemplos dos slides |

Os arquivos de `dados/` podem ser editados, e as telas também carregam arquivos próprios:

- Roteiro: uma atividade por linha, `nome inicio termino valor`
- Mochila: `W <capacidade>` na primeira linha e depois `nome peso valor`

## Screenshots

### Menu principal
![menu](image.png)

### Roteiro do dia
![interval-scheduling](image-1.png)

### Arrumar a mochila
![knapsack](image-2.png)

## Vídeo
https://youtu.be/Nm0hlxGLEPM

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