# L2SAT — Implementação e Análise de uma Máquina de Turing

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/realshaked/L2SAT-Maquina-de-Turing/blob/main/notebook/L2SAT_Maquina_de_Turing.ipynb)

Trabalho acadêmico de Teoria da Computação: uma **Máquina de Turing determinística de fita única**,
implementada em Python, que **decide L2SAT** (fórmulas 2-FNC satisfatíveis), com análise empírica da
sua complexidade de tempo.

## Integrantes

| Nome | Matrícula |
|---|---|
| _Nome do integrante 1_ | _matrícula_ |
| _Nome do integrante 2_ | _matrícula_ |
| _Nome do integrante 3_ | _matrícula_ |

Para o notebook, edite também a lista `INTEGRANTES` em `scripts/gerar_notebook.py` e regenere-o.

## Objetivo

Definir a codificação e a linguagem L2SAT; projetar e implementar uma MT que a decida; validá-la com
testes; e medir o número de transições em função do tamanho da entrada, comparando com a teoria.

## Resultados

- **A entrada:** fórmulas 2-FNC com variáveis a–z e a negação escrita com `-`, por exemplo
  `(a|-b)(b|c)` para $(a \lor \neg b) \land (b \lor c)$.
- **A máquina:** 313 estados, 49 símbolos de fita e 9.199 transições. Ela decide o
  critério de Aspvall, Plass e Tarjan (1979), $x \rightsquigarrow \neg x$ e $\neg x \rightsquigarrow x$,
  marcando ocorrências de literais na própria fórmula escrita na fita.
- **Correção:** 39 testes automatizados; 100% de concordância com algoritmos convencionais.
- **Experimento:** 18.000 execuções (3 séries × 30 tamanhos × 20 instâncias × 10 execuções), com
  palavras de 12 a 186 símbolos. O crescimento é polinomial, entre quadrático e cúbico:
  $N^{2,27}$ (aleatória), $N^{2,61}$ (principal), $N^{2,79}$ (pior caso).
  O modelo de custo teórico explica os passos com $R^2 = 0{,}99992$.

![Passos × tamanho](resultados/graficos/grafico1_passos_vs_tamanho.png)

## Como executar

**No Google Colab:** clique no selo acima e use *Ambiente de execução → Executar tudo* (menos de 5 minutos).
Passo a passo em [`docs/tutorial_colab.md`](docs/tutorial_colab.md).

**No computador** (Python 3 e `pip install -r requirements.txt`):

```bash
python -m unittest discover -s tests -v              # 39 testes
python src/maquina_turing.py "(a|-b)(b|c)"           # executa a MT sobre uma palavra
python scripts/analisar_resultados.py --doc          # gráficos e tabelas a partir do CSV
python scripts/executar_experimentos.py              # repete o experimento (cerca de 14 min)
python scripts/gerar_notebook.py                     # regenera o notebook a partir de src/
python scripts/executar_notebook.py                  # executa o notebook e grava as saídas
```

## Tecnologias

Python 3 (o simulador usa só a biblioteca padrão), NumPy, pandas, Matplotlib, `unittest` e Google Colab.

## Estrutura

```
notebook/    L2SAT_Maquina_de_Turing.ipynb — o trabalho completo e executável (para apresentar)
src/         delta_l2sat.py (a 7-upla), maquina_turing.py (classe TuringMachine), codificacao.py,
             gerador_instancias.py, algoritmo_referencia.py (conferência), experimentos.py
tests/       test_maquina_turing.py — 39 testes
resultados/  dados_experimentais.csv (18.000 execuções), resumos, ajustes e graficos/
docs/        textos completos de cada etapa (demonstrações, definição formal, testes, análise),
             auditoria dos requisitos e tutoriais de GitHub e Colab
scripts/     geração do notebook, das tabelas, dos relatórios e do experimento
```

O código existe só em `src/`: o notebook e as tabelas da definição formal são gerados a partir dele, e
os testes falham se a documentação deixar de corresponder à máquina.

## Referências principais

- ASPVALL, B.; PLASS, M. F.; TARJAN, R. E. A linear-time algorithm for testing the truth of certain
  quantified boolean formulas. *Information Processing Letters*, v. 8, n. 3, p. 121–123, 1979.
- HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. *Introduction to Automata Theory, Languages, and
  Computation*. 3. ed. Addison-Wesley, 2006.
- SIPSER, M. *Introdução à Teoria da Computação*. Tradução da 2. ed. Thomson Learning, 2007.
