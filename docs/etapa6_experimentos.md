# Análise Empírica de Complexidade — L2SAT

> **Etapa 6 do projeto.** Código em [`src/experimentos.py`](../src/experimentos.py); dados brutos em
> [`resultados/dados_experimentais.csv`](../resultados/dados_experimentais.csv), uma linha por execução.
> As partes marcadas como *geradas* vêm de `python scripts/analisar_resultados.py --doc`; os valores
> citados no texto foram copiados delas.

---

## 1. Desenho experimental

**Medidas.** A medida principal é o **número de transições** (passos) da MT, que é o tempo da máquina
segundo a definição formal. O tempo em segundos (`time.perf_counter` em volta de `execute()`) é
complementar. Também são registrados $N = |w|$, $n$, $m$, $k$ e o resultado (conferido com a
referência SCC).

| Série | Famílias do gerador | Finalidade |
|---|---|---|
| `principal` | `satisfativel` e `insatisfativel`, alternadas | caso médio com 50% SAT e 50% UNSAT por construção |
| `aleatoria` | `aleatoria` com $m/n = 1$ | instâncias puramente aleatórias, na razão do limiar de satisfatibilidade (Chvátal & Reed, 1992; Goerdt, 1996) |
| `pior_caso` | `cadeia_sat` e `cadeia_insat`, alternadas | cadeias longas de implicação, para exigir mais processamento |

**Tamanhos.** $m = n = 2, \dots, 31$, com nomes de largura fixa $k = \lceil \log_2 n \rceil$, o que dá
**30 tamanhos de palavra**, de $|w| = 14$ a $465$ ($|w| = m(2k+5)$).

**Instâncias × execuções.** Em cada série e tamanho, **20 instâncias** (fórmulas diferentes, com
semente própria) e **10 execuções** de cada uma, ou seja, 18.000 execuções ao todo. Como a MT é
determinística, as 10 execuções dão o mesmo número de passos (conferido); a variação dos passos vem das
instâncias e forma as barras de erro. O tempo varia entre execuções, por isso usamos a mediana das 10.

**Limite de passos.** O dobro de uma cota superior para o custo da máquina. Uma execução que o
atingisse seria registrada como `INTERROMPIDA` e relatada à parte.

**Ajustes.** Sobre a média de passos $T(N)$: potência livre $aN^b$ (regressão log-log, com IC 95% do
expoente) e as referências $cN$, $cN^2$, $cN^3$ e $ae^{bN}$, comparadas pelo erro relativo médio.

**Teste do modelo de custo.** Para cada instância, `contar_trabalho` calcula em Python, **sem executar
a MT**, o número $C$ de chamadas da sub-rotina (partidas, expansões e conferências). Ajusta-se então
$T - (2N + 2) \approx \alpha\, CkN + \beta\, CN + \gamma\, 2mN$. Pela contagem de varreduras da Etapa 3,
espera-se $\alpha \approx 2$, $\beta$ entre 5 e 6 e $\gamma \approx 4$.

**Reprodução.** `python scripts/executar_experimentos.py` (cerca de 1h40) e
`python scripts/analisar_resultados.py --doc`.

---

## 2. Verificações da execução

<!-- GERADO:verificacoes -->
- Execuções: **18.000** (3 séries × 30 tamanhos × 20 instâncias × 10 execuções).
- Instâncias distintas: **1.800**; tamanhos de palavra distintos por série: principal: 30, aleatoria: 30, pior_caso: 30.
- Determinismo: em **90 de 90** grupos (série × tamanho), as 10 execuções de cada instância deram exatamente o mesmo número de passos.
- Concordância com a referência (SCC): **100,00%** das execuções.
- Execuções interrompidas pelo limite de passos: **0**; a execução que mais se aproximou do limite usou 29,30% dele.
- Ambiente: Python 3.14.4, Windows-11-10.0.26300-SP0; duração total 101,7 min; concluído em 2026-11-26T21:09:36.
<!-- /GERADO:verificacoes -->

---

## 3. Resultados

### 3.1 Gráfico 1 — Passos × tamanho

![Gráfico 1](../resultados/graficos/grafico1_passos_vs_tamanho.png)

O crescimento é claramente mais que linear nas três séries. A dispersão entre instâncias é grande nas
séries principal e aleatória e regular no pior caso. Como a MT é determinística, essa dispersão vem
das próprias fórmulas, não de ruído de medição.

### 3.2 Gráfico 2 — Padrão de crescimento

![Gráfico 2](../resultados/graficos/grafico2_comparacao_curvas.png)

<!-- GERADO:ajustes -->
| Série | Expoente b (T ≈ a·N^b) | IC 95% de b | R² (log) | Erro médio: c·N | c·N² | c·N³ | a·e^(bN) | a·N^b |
|---|---|---|---|---|---|---|---|---|
| principal | **2,49** | [2,43; 2,56] | 0,9961 | 274% | 42% | 33% | 105% | 10% |
| aleatoria | **2,25** | [2,19; 2,32] | 0,9940 | 186% | 23% | 53% | 93% | 14% |
| pior_caso | **2,67** | [2,63; 2,70] | 0,9990 | 386% | 62% | 20% | 126% | 6% |
<!-- /GERADO:ajustes -->

Em escala log-log, os pontos formam aproximadamente retas, a assinatura de um crescimento polinomial. A
potência livre é o melhor modelo nas três séries, com expoentes de **2,25** (aleatória), **2,49**
(principal) e **2,67** (pior caso), e todos os intervalos de confiança estão **entre 2 e 3**. Os
modelos linear (erros de 186% a 386%) e exponencial (de 93% a 126%) são rejeitados.

### 3.3 Gráfico 3 — Tempo de execução

![Gráfico 3](../resultados/graficos/grafico3_tempo_vs_tamanho.png)

O tempo tem a mesma forma das curvas de passos, porque é proporcional a eles: a inclinação de tempo
contra passos, em escala log-log, é praticamente 1, com cerca de 100 ns por passo (Seção 3.5). Ele mede a
velocidade do simulador, não a complexidade da máquina.

### 3.4 Gráfico 4 — Teste do modelo de custo

![Gráfico 4](../resultados/graficos/grafico4_modelo_de_custo.png)

<!-- GERADO:modelo -->
| Coeficiente | Significado | Valor ajustado |
|---|---|---|
| α | varreduras por bit do nome, por chamada da sub-rotina | 1,89 |
| β | varreduras fixas por chamada (marcar candidatas, conferir, aplicar, buscar a próxima disparada) | 5,92 |
| γ | varreduras de encerramento de cada partida | 4,30 |

**R² = 0,999992**; erro relativo mediano **0,48%**; maior erro relativo 9,11% (sobre 1.800 instâncias).

| Série | Expansões por partida, E_s (maior m) | E_s cresce como | Chamadas da sub-rotina crescem como | Passos crescem como |
|---|---|---|---|---|
| principal | 27,5 (de no máximo 62) | m^0,82 | m^1,71 | N^2,49 |
| aleatoria | 3,9 (de no máximo 62) | m^0,64 | m^1,44 | N^2,25 |
| pior_caso | 46,5 (de no máximo 62) | m^1,00 | m^1,92 | N^2,67 |

Expoente aparente que o modelo de custo produz **nesta mesma faixa de tamanhos**: **1,92** se nenhuma partida expandisse (E_s = 0, melhor caso) e **2,70** se toda partida expandisse todas as 2m ocorrências (pior caso teórico).
<!-- /GERADO:modelo -->

O modelo de custo da Etapa 3 explica os passos medidos quase exatamente, e as constantes ajustadas
coincidem com as contagens de varreduras. A diferença entre as séries está no número de expansões por
partida, $E_s$: ele cresce linearmente com $m$ no pior caso e mais devagar nas outras séries, e isso
basta para ordenar os expoentes.

### 3.5 Números de destaque

<!-- GERADO:destaques -->
- Série aleatória: **98%** das 600 instâncias são satisfatíveis (entre 90% e 100% por tamanho; 99% nos 10 menores tamanhos e 98% nos 10 maiores).
- Série principal, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,88**; média das insatisfatíveis / média das satisfatíveis = **9,7×**.
- Série aleatoria, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,37**.
- Série pior_caso, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,33**; média das insatisfatíveis / média das satisfatíveis = **2,0×**.
- Série pior_caso, só os tamanhos com k = 5 fixo (m = 17 a 31): expoente = **2,94**.
- Tempo × passos (todas as instâncias): correlação em escala log = **0,9997**; inclinação log-log = **1,001**; tempo por passo nas execuções com ao menos 100 mil passos: mediana **106 ns** (de 98 a 271 ns).
<!-- /GERADO:destaques -->

---

## 4. Discussão

**Padrão.** O crescimento é polinomial, entre quadrático e cúbico, e depende da estrutura das
instâncias. A teoria previa a faixa ($\Omega(N^2)$ a $O(N^3)$); o experimento mostrou onde cada tipo de
instância cai.

**Teoria × prática.** O algoritmo de Aspvall, Plass e Tarjan é $O(n + m)$ numa RAM. Na MT, cada
operação elementar vira varreduras: comparar dois nomes custa $O(kN)$, achar a próxima ocorrência
disparada custa $O(N)$, e a alcançabilidade é calculada a partir de cada uma das $2m$ ocorrências, em
vez de as componentes conexas serem calculadas de uma vez. A máquina não guarda grafo, fila nem
vetores: tudo são marcas na própria entrada, e cada consulta a essas marcas é uma varredura.

**Por que o pior caso não chega a $N^3$.** Com $E_s \propto m$, $T \approx c\,m^2kN = c\,N^3 \cdot
k/(2k+5)^2$. O fator $k/(2k+5)^2$ diminui devagar à medida que $k$ cresce, de modo que,
assintoticamente, o pior caso é $\Theta(N^3/\log N)$. Com $k$ fixo ($m = 17$ a $31$), o expoente medido
é 2,94, praticamente cúbico. Termos de ordem menor também reduzem a inclinação nos tamanhos pequenos.

**Satisfatíveis × insatisfatíveis.** As instâncias insatisfatíveis custam mais (9,7 vezes na série
principal e 2,0 vezes no pior caso, no maior tamanho): os literais condenados alcançam cadeias longas, e
a máquina não tem parada antecipada.

---

## 5. Tabela comparativa: complexidade teórica × resultado empírico

| Aspecto | Complexidade teórica | Resultado empírico |
|---|---|---|
| **Tempo** | 2-SAT: $O(n + m)$ numa RAM. Esta MT: $\Omega(N^2)$ a $O(N^3)$, e $\Theta(N^3/\log N)$ no pior caso com $n \propto m$ | $N^{2,25}$ (aleatória), $N^{2,49}$ (principal), $N^{2,67}$ (pior caso; 2,94 com $k$ fixo) |
| **Crescimento** | polinomial | polinomial, entre quadrático e cúbico; linear e exponencial rejeitados |
| **Modelo computacional** | MT de fita única: sem acesso aleatório, cada operação é uma varredura | $\alpha = 1,89$, $\beta = 5,92$, $\gamma = 4,30$, com $R^2 = 0,99999$; o tempo em segundos é proporcional aos passos |
| **Observações** | a teoria dá a faixa, mas não onde cada tipo de instância cai | insatisfatíveis custam de 2 a 10 vezes mais; nenhuma execução interrompida; 100% de concordância com a referência |

---

## 6. Limitações

1. **Faixa de tamanhos** limitada a 465 símbolos pelo tempo de simulação em Python, o que não permite
   distinguir empiricamente $N^3$ de $N^3/\log N$.
2. **Razão $m/n = 1$ fixa.**
3. **Poucas insatisfatíveis aleatórias:** 98% das fórmulas aleatórias saíram satisfatíveis, porque o
   limiar $m/n = 1$ é assintótico (a transição ocorre numa janela de largura proporcional a
   $n^{-1/3}$; Bollobás et al., 2001). A proporção equilibrada foi garantida pela série principal.
4. **Pior caso construído**, não demonstrado: as cadeias chegaram a cerca de 75% das expansões máximas.
5. **Tempos** medidos num único computador.

**Referência adicional:** BOLLOBÁS, B.; BORGS, C.; CHAYES, J. T.; KIM, J. H.; WILSON, D. B. The scaling
window of the 2-SAT transition. *Random Structures & Algorithms*, v. 18, n. 3, p. 201–256, 2001.
