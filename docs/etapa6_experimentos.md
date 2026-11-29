# Análise Empírica de Complexidade — L2SAT

> **Etapa 6 do projeto.** Código em [`src/experimentos.py`](../src/experimentos.py); dados brutos em
> [`resultados/dados_experimentais.csv`](../resultados/dados_experimentais.csv), uma linha por execução.
> As partes marcadas como *geradas* vêm de `python scripts/analisar_resultados.py --doc`; os valores
> citados no texto foram copiados delas.

---

## 1. Desenho experimental

**Medidas.** A medida principal é o **número de transições** (passos) da MT, que é o tempo da máquina
segundo a definição formal. O tempo em segundos (`time.perf_counter` em volta de `execute()`) é
complementar. Também são registrados $N = |w|$, $n$, $m$, $t$ (literais negados) e o resultado (conferido com a
referência SCC).

| Série | Famílias do gerador | Finalidade |
|---|---|---|
| `principal` | `satisfativel` e `insatisfativel`, alternadas | caso médio com 50% SAT e 50% UNSAT por construção |
| `aleatoria` | `aleatoria` com $m/n = 1$ (até 26 variáveis) | instâncias puramente aleatórias, na razão do limiar de satisfatibilidade (Chvátal & Reed, 1992; Goerdt, 1996) |
| `pior_caso` | `cadeia_sat` e `cadeia_insat`, alternadas | cadeias longas de implicação, para exigir mais processamento |

**Tamanhos.** $m = 2, \dots, 31$ cláusulas e $n = \min(m, 26)$ variáveis (as letras a–z), com exatamente
$t = m$ literais negados, o que dá **30 tamanhos de palavra**, de $|w| = 12$ a $186$
($|w| = 5m + t = 6m$). Como o `-` muda o tamanho, o gerador repete a fórmula até ter exatamente $t$
literais negados, e assim todas as instâncias de um tamanho têm palavras do mesmo comprimento.

**Instâncias × execuções.** Em cada série e tamanho, **20 instâncias** (fórmulas diferentes, com
semente própria) e **10 execuções** de cada uma, ou seja, 18.000 execuções ao todo. Como a MT é
determinística, as 10 execuções dão o mesmo número de passos (conferido); a variação dos passos vem das
instâncias e forma as barras de erro. O tempo varia entre execuções, por isso usamos a mediana das 10.

**Limite de passos.** O dobro de uma cota superior para o custo da máquina. Uma execução que o
atingisse seria registrada como `INTERROMPIDA` e relatada à parte.

**Ajustes.** Sobre a média de passos $T(N)$: potência livre $aN^b$ (regressão log-log, com IC 95% do
expoente) e as referências $cN$, $cN^2$, $cN^3$ e $ae^{bN}$, comparadas pelo erro relativo médio.

**Teste do modelo de custo.** Para cada instância, `contar_trabalho` calcula em Python, **sem executar
a MT**, o número $P = 2m$ de partidas, o de expansões $E$ e o de conferências $Q$ da fase 3. Ajusta-se
então $T - (2N + 2) \approx \alpha\, PN + \beta\, EN + \gamma\, QN$. Pela contagem de varreduras da Etapa 3, cada
coeficiente é no máximo $9$, $5$ e $7$ varreduras completas; como parte das varreduras é parcial (a
cabeça não percorre sempre a fita inteira), os valores ajustados ficam abaixo desses limites.

**Reprodução.** `python scripts/executar_experimentos.py` (cerca de 14 minutos) e
`python scripts/analisar_resultados.py --doc`.

---

## 2. Verificações da execução

<!-- GERADO:verificacoes -->
- Execuções: **18.000** (3 séries × 30 tamanhos × 20 instâncias × 10 execuções).
- Instâncias distintas: **1.800**; tamanhos de palavra distintos por série: principal: 30, aleatoria: 30, pior_caso: 30.
- Determinismo: em **90 de 90** grupos (série × tamanho), as 10 execuções de cada instância deram exatamente o mesmo número de passos.
- Concordância com a referência (SCC): **100,00%** das execuções.
- Execuções interrompidas pelo limite de passos: **0**; a execução que mais se aproximou do limite usou 25,56% dele.
- Ambiente: Python 3.12.0, Windows-10-10.0.19045-SP0; duração total 13,6 min; concluído em 2026-11-29T11:58:51.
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
| principal | **2,61** | [2,55; 2,67] | 0,9965 | 181% | 42% | 20% | 58% | 8% |
| aleatoria | **2,27** | [2,19; 2,34] | 0,9926 | 112% | 20% | 40% | 46% | 11% |
| pior_caso | **2,79** | [2,75; 2,83] | 0,9985 | 229% | 56% | 11% | 62% | 6% |
<!-- /GERADO:ajustes -->

Em escala log-log, os pontos formam aproximadamente retas, a assinatura de um crescimento polinomial. A
potência livre é o melhor modelo nas três séries, com expoentes de **2,27** (aleatória),
**2,61** (principal) e **2,79** (pior caso), e todos os intervalos de confiança estão
**entre 2,19 e 2,83**. Os modelos linear (erros de 112% a 229%) e exponencial
(de 46% a 62%) são rejeitados.

### 3.3 Gráfico 3 — Tempo de execução

![Gráfico 3](../resultados/graficos/grafico3_tempo_vs_tamanho.png)

O tempo tem a mesma forma das curvas de passos, porque é proporcional a eles: a inclinação de tempo
contra passos, em escala log-log, é praticamente 1, com cerca de 152 ns por passo (Seção 3.5). Ele mede a
velocidade do simulador, não a complexidade da máquina.

### 3.4 Gráfico 4 — Teste do modelo de custo

![Gráfico 4](../resultados/graficos/grafico4_modelo_de_custo.png)

<!-- GERADO:modelo -->
| Coeficiente | Significado | Valor ajustado |
|---|---|---|
| α | varreduras de cada partida (buscar o delimitador, sub-rotina, encerrar e limpar as marcas) | 7,20 |
| β | varreduras de cada expansão (buscar a próxima disparada e rodar a sub-rotina) | 3,05 |
| γ | varreduras de cada conferência da fase 3 | 4,62 |

**R² = 0,999917**; erro relativo mediano **1,49%**; maior erro relativo 19,00% (sobre 1.800 instâncias).

| Série | Expansões por partida, E_s (maior m) | E_s cresce como | Chamadas da sub-rotina crescem como | Passos crescem como |
|---|---|---|---|---|
| principal | 19,1 (de no máximo 62) | m^0,87 | m^1,76 | N^2,61 |
| aleatoria | 8,5 (de no máximo 62) | m^0,59 | m^1,44 | N^2,27 |
| pior_caso | 51,4 (de no máximo 62) | m^1,02 | m^1,94 | N^2,79 |

Expoente aparente que o modelo de custo produz **nesta mesma faixa de tamanhos**: **1,98** se nenhuma partida expandisse (E_s = 0, melhor caso) e **2,87** se toda partida expandisse todas as 2m ocorrências (pior caso teórico).
<!-- /GERADO:modelo -->

O modelo de custo da Etapa 3 explica os passos medidos quase exatamente ($R^2 = 0,99992$), e as
constantes ajustadas ficam abaixo dos limites de varreduras completas, como esperado. A diferença entre
as séries está no número de expansões por partida, $E_s$: ele cresce linearmente com $m$ no pior caso
(expoente 1,02) e mais devagar nas outras séries, e isso basta para ordenar os expoentes.

### 3.5 Números de destaque

<!-- GERADO:destaques -->
- Série aleatória: **98%** das 600 instâncias são satisfatíveis (entre 90% e 100% por tamanho; 98% nos 10 menores tamanhos e 97% nos 10 maiores).
- Série principal, maior tamanho (|w| = 186): coeficiente de variação dos passos entre as 20 instâncias = **0,97**; média das insatisfatíveis / média das satisfatíveis = **6,5×**.
- Série aleatoria, maior tamanho (|w| = 186): coeficiente de variação dos passos entre as 20 instâncias = **0,84**; média das insatisfatíveis / média das satisfatíveis = **5,1×**.
- Série pior_caso, maior tamanho (|w| = 186): coeficiente de variação dos passos entre as 20 instâncias = **0,22**; média das insatisfatíveis / média das satisfatíveis = **1,5×**.
- Série pior_caso, só os 15 maiores tamanhos (m = 17 a 31): expoente = **3,09**.
- Tempo × passos (todas as instâncias): correlação em escala log = **0,9987**; inclinação log-log = **1,003**; tempo por passo nas execuções com ao menos 100 mil passos: mediana **152 ns** (de 127 a 252 ns).
<!-- /GERADO:destaques -->

---

## 4. Discussão

**Padrão.** O crescimento é polinomial, entre quadrático e cúbico, e depende da estrutura das
instâncias. A teoria previa a faixa ($\Omega(N^2)$ a $O(N^3)$); o experimento mostrou onde cada tipo de
instância cai.

**Teoria × prática.** O algoritmo de Aspvall, Plass e Tarjan é $O(n + m)$ numa RAM. Na MT, cada
operação elementar vira varreduras: ler a origem e levá-la ao marcador custa $O(N)$, achar a próxima
ocorrência disparada custa $O(N)$, e a alcançabilidade é calculada a partir de cada uma das $2m$
ocorrências, em vez de as componentes conexas serem calculadas de uma vez. A máquina não guarda grafo,
fila nem vetores: tudo são marcas na própria entrada, e cada consulta a essas marcas é uma varredura.

**O pior caso e o expoente 3.** Com $E_s \propto m$, o modelo dá
$T \approx (\alpha \cdot 2m + \beta \cdot 2m\,E_s)\,N$: o primeiro termo é $\Theta(N^2)$ e o segundo é
$\Theta(N^3)$. O expoente ajustado a toda a faixa fica abaixo de 3 porque nos tamanhos pequenos o termo
quadrático ainda pesa. No maior tamanho ($m = 31$) o termo cúbico já responde por 96% dos passos, e nos
15 maiores tamanhos o expoente local é 3,09, praticamente cúbico. Ele passa um pouco de 3 porque a fração
de ocorrências alcançadas por partida, $E_s / 2m$, ainda cresce com $m$; como $T = O(N^3)$, essa fração
tem limite e o expoente local não pode se manter acima de 3. Um anel com cláusulas repetidas, em que toda
partida alcança $\Theta(m)$ ocorrências, chega a $T(N) \approx 0{,}18\,N^3$.

**Satisfatíveis × insatisfatíveis.** As instâncias insatisfatíveis custam mais (6,5 vezes na
série principal e 1,5 vezes no pior caso, no maior tamanho): os literais condenados
alcançam cadeias longas, e a fase 3 ainda precisa conferir cada um deles.

---

## 5. Tabela comparativa: complexidade teórica × resultado empírico

| Aspecto | Complexidade teórica | Resultado empírico |
|---|---|---|
| **Tempo** | 2-SAT: $O(n + m)$ numa RAM. Esta MT: $\Omega(N^2)$ a $O(N^3)$, atingido por fórmulas com cláusulas repetidas | $N^{2,27}$ (aleatória), $N^{2,61}$ (principal), $N^{2,79}$ (pior caso; 3,09 nos 15 maiores tamanhos) |
| **Crescimento** | polinomial | polinomial, entre quadrático e cúbico; linear e exponencial rejeitados (erros de 46% a 229%) |
| **Modelo computacional** | MT de fita única: sem acesso aleatório, cada operação é uma varredura | $\alpha = 7,20$, $\beta = 3,05$, $\gamma = 4,62$, com $R^2 = 0{,}99992$; o tempo em segundos é proporcional aos passos |
| **Observações** | a teoria dá a faixa, mas não onde cada tipo de instância cai | no maior tamanho, insatisfatíveis custam 6,5 vezes mais (principal) e 1,5 vezes (pior caso); nenhuma execução interrompida; 100% de concordância com a referência |

---

## 6. Limitações

1. **Faixa de tamanhos** limitada a 186 símbolos e a 26 variáveis (as letras a–z); o tempo de
   simulação em Python também limita o tamanho máximo.
2. **Razão $m/n$:** igual a 1 até $m = 26$; para $m$ de 27 a 31, $n$ fica em 26 e a razão sobe até
   $31/26$.
3. **Poucas insatisfatíveis aleatórias:** 98% das fórmulas aleatórias saíram satisfatíveis,
   porque o limiar $m/n = 1$ é assintótico (a transição ocorre numa janela de largura proporcional a
   $n^{-1/3}$; Bollobás et al., 2001). A proporção equilibrada foi garantida pela série principal.
4. **Pior caso construído**, não demonstrado: as cadeias chegaram a cerca de 83% das expansões
   máximas por partida.
5. **Tempos** medidos num único computador.

**Referência adicional:** BOLLOBÁS, B.; BORGS, C.; CHAYES, J. T.; KIM, J. H.; WILSON, D. B. The scaling
window of the 2-SAT transition. *Random Structures & Algorithms*, v. 18, n. 3, p. 201–256, 2001.
