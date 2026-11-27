# L2SAT — Implementação e Análise de uma Máquina de Turing

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/realshaked/L2SAT-Maquina-de-Turing/blob/main/notebook/L2SAT_Maquina_de_Turing.ipynb)

Trabalho acadêmico de Teoria da Computação. Uma **Máquina de Turing determinística de fita única**,
implementada em Python, que **decide a linguagem L2SAT**: o conjunto das fórmulas booleanas na forma
normal conjuntiva com dois literais por cláusula (2-FNC) que são satisfatíveis. O trabalho inclui a
análise empírica da complexidade de tempo da máquina.

## Objetivo

- Definir formalmente a codificação das fórmulas 2-FNC e a linguagem L2SAT.
- Projetar uma Máquina de Turing que decida L2SAT e apresentar sua 7-upla
  $(Q, \Sigma, \Gamma, \delta, q_0, B, F)$.
- Implementá-la em Python, com fita infinita, contador de passos e limite de passos.
- Validar a implementação com testes automatizados e algoritmos de referência independentes.
- Medir o número de transições em função do tamanho da entrada e comparar com a complexidade teórica.

## Integrantes

| Nome | Matrícula | GitHub |
|---|---|---|
| _Nome do integrante 1_ | _matrícula_ | _@usuário_ |
| _Nome do integrante 2_ | _matrícula_ | _@usuário_ |
| _Nome do integrante 3_ | _matrícula_ | _@usuário_ |

## A máquina em resumo

A máquina decide o critério de Aspvall, Plass e Tarjan (1979): uma fórmula 2-FNC é insatisfatível se e
somente se existe uma variável $x$ tal que $x$ alcança $\neg x$ e $\neg x$ alcança $x$ no grafo de
implicação. Em vez de construir o grafo, ela marca as ocorrências de literais **na própria fórmula**
escrita na fita.

| Componente | Valor |
|---|---|
| Estados ($Q$) | 51 |
| Alfabeto de entrada ($\Sigma$) | `( ) \| + - 0 1` (7 símbolos) |
| Alfabeto da fita ($\Gamma$) | 32 símbolos |
| Transições ($\delta$) | 734, descritas por 128 regras |
| Fases | validação → propagação de marcas a partir de cada literal → conferência de pares contraditórios |

Exemplo de codificação: $(x_1 \lor \neg x_2) \land (x_2 \lor x_3)$ é a palavra `(+1|-10)(+10|+11)`.

## Resultados

- **Correção.** 33 testes automatizados passam. A máquina concorda com o algoritmo de referência (SCC
  de Kosaraju e força bruta) em 100% das execuções comparadas. Todas as 7 mutações introduzidas de
  propósito na função de transição foram detectadas pelos testes.
- **Experimento.** 3 séries × 30 tamanhos de palavra × 20 instâncias × 10 execuções = **18.000
  execuções**, sem nenhuma interrompida pelo limite de passos.
- **Crescimento observado:** polinomial, entre quadrático e cúbico, dependendo da estrutura das
  instâncias.

| Série | Expoente estimado ($T \approx a N^b$) | IC 95% |
|---|---|---|
| aleatória ($m/n = 1$) | 2,25 | [2,19; 2,32] |
| principal (50% satisfatíveis) | 2,49 | [2,43; 2,56] |
| pior caso (cadeias de implicação) | 2,67 | [2,63; 2,70] |

- **Teoria × prática.** O modelo de custo derivado da definição formal explica o número de passos
  medido com $R^2 = 0{,}99999$ (erro mediano de 0,5%). O algoritmo convencional é linear numa máquina
  RAM; a diferença para a MT é o custo de não ter acesso aleatório, pois cada consulta vira uma
  varredura da fita.

![Passos × tamanho](resultados/graficos/grafico1_passos_vs_tamanho.png)

![Modelo de custo × medição](resultados/graficos/grafico7_modelo_de_custo.png)

A análise completa está no notebook (seções 5 e 6) e em [`docs/etapa6_experimentos.md`](docs/etapa6_experimentos.md).

## Tecnologias

- **Python 3** (testado com 3.14; compatível com as versões do Google Colab). O simulador usa apenas a
  biblioteca padrão.
- **NumPy, pandas e Matplotlib**, para os experimentos, tabelas e gráficos.
- **unittest** (biblioteca padrão), para os testes.
- **Jupyter Notebook / Google Colab**, para o relatório executável.

## Estrutura de diretórios

```
L2SAT-Maquina-de-Turing/
├── README.md                        este arquivo
├── requirements.txt                 bibliotecas necessárias
├── .gitignore                       arquivos que o Git deve ignorar
├── notebook/
│   └── L2SAT_Maquina_de_Turing.ipynb    notebook do Colab: relatório completo e executável
├── src/                             código-fonte
│   ├── delta_l2sat.py               a 7-upla da MT de L2SAT (estados, alfabetos, δ) escrita como dados
│   ├── maquina_turing.py            classe TuringMachine (simulador do template) e funções de execução
│   ├── codificacao.py               codificação ⟨φ⟩ das fórmulas, validação e exibição
│   ├── gerador_instancias.py        geração reprodutível de instâncias (5 famílias)
│   ├── algoritmo_referencia.py      2-SAT por SCC (Kosaraju) e força bruta, só para conferência
│   └── experimentos.py              medição, agregação, ajustes de modelos e gráficos
├── tests/
│   └── test_maquina_turing.py       33 testes automatizados (unittest)
├── resultados/
│   ├── dados_experimentais.csv      as 18.000 execuções do experimento (uma linha por execução)
│   ├── por_instancia.csv            uma linha por instância, com as contagens do modelo de custo
│   ├── resumo_por_tamanho.csv       médias, desvios e intervalos de confiança por série e tamanho
│   ├── ajustes.csv                  expoentes e erros dos modelos de crescimento
│   ├── ambiente.json                versões, parâmetros e duração da execução
│   ├── execucao.log                 registro do progresso do experimento
│   └── graficos/                    os 7 gráficos da análise (PNG)
├── docs/                            textos de cada etapa e tutoriais
│   ├── etapa2_fundamentacao.md      problema, codificação, linguagem, estratégia e demonstrações
│   ├── etapa3_definicao_formal.md   definição formal da MT (7-upla, estados, δ, diagramas)
│   ├── delta_l2sat_completa.csv     a função de transição completa (734 linhas)
│   ├── etapa4_implementacao.md      explicação da implementação
│   ├── etapa5_testes.md             relatório de testes e validação
│   ├── etapa6_experimentos.md       análise empírica de complexidade
│   ├── tutorial_github.md           como publicar e atualizar o projeto no GitHub
│   └── tutorial_colab.md            como abrir e executar o notebook no Google Colab
└── scripts/                         automação (geração de tabelas, notebook e experimentos)
    ├── atualizar_tabelas_delta.py   regenera as tabelas da definição formal a partir do código
    ├── gerar_relatorio_testes.py    roda os testes e regenera o relatório de testes
    ├── executar_experimentos.py     roda o experimento (cerca de 1h40 num computador comum)
    ├── analisar_resultados.py       gera gráficos e tabelas a partir do CSV, sem rodar a MT de novo
    ├── gerar_notebook.py            monta o notebook a partir de src/, tests/ e docs/
    └── executar_notebook.py         executa o notebook do início ao fim e grava as saídas
```

O código existe em um só lugar, `src/`. O notebook, as tabelas da definição formal e os relatórios
são **gerados** a partir dele, e testes automáticos falham se a documentação deixar de corresponder à
máquina.

## Como executar

### No Google Colab (sem instalar nada)

1. Clique no selo **Abrir no Colab**, no topo desta página.
2. No Colab, use **Ambiente de execução → Executar tudo**.
3. Em poucos minutos, todas as seções são executadas: definição formal, demonstrações, testes e
   análise. Os dados do experimento completo são baixados deste repositório.

Passo a passo detalhado em [`docs/tutorial_colab.md`](docs/tutorial_colab.md).

### No computador

Na pasta do projeto, num terminal:

```bash
pip install -r requirements.txt                       # instala numpy, pandas e matplotlib
python -m unittest discover -s tests -v               # roda os 33 testes
python src/maquina_turing.py "(+1|-10)(+10|+1)"       # executa a MT sobre uma palavra
python src/maquina_turing.py "(+1|+1)(-1|-1)" --historico 10   # mostra os 10 primeiros passos
python scripts/analisar_resultados.py                 # regera gráficos e tabelas a partir do CSV
```

Para repetir o experimento inteiro (cerca de 1h40) ou uma versão reduzida:

```bash
python scripts/executar_experimentos.py
python scripts/executar_experimentos.py --m-max 12 --execucoes 2 --pasta resultados_teste
```

Depois de alterar `src/`, `tests/` ou `docs/`, regenere o notebook:

```bash
python scripts/gerar_notebook.py
python scripts/executar_notebook.py
```

## Reprodutibilidade

Cada instância é gerada com uma semente própria e registrada no CSV. A mesma semente produz sempre a
mesma fórmula e, como a máquina é determinística, o mesmo número de passos em qualquer computador. Só
os tempos em segundos variam de uma máquina para outra.

## Referências principais

- ASPVALL, B.; PLASS, M. F.; TARJAN, R. E. A linear-time algorithm for testing the truth of certain
  quantified boolean formulas. *Information Processing Letters*, v. 8, n. 3, p. 121–123, 1979.
- HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. *Introduction to Automata Theory, Languages, and
  Computation*. 3. ed. Addison-Wesley, 2006.
- SIPSER, M. *Introdução à Teoria da Computação*. Tradução da 2. ed. Thomson Learning, 2007.

A lista completa está na seção 8 do notebook e em [`docs/etapa2_fundamentacao.md`](docs/etapa2_fundamentacao.md).
