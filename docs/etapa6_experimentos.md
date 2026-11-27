# Análise Empírica de Complexidade — L2SAT

> **Etapa 6 do projeto.** Fonte das seções 5 (análise de complexidade) e 6 (discussão) do notebook.
> Código em [`src/experimentos.py`](../src/experimentos.py). Dados brutos em
> [`resultados/dados_experimentais.csv`](../resultados/dados_experimentais.csv), uma linha por execução.
> As tabelas e listas marcadas como *geradas* foram produzidas por
> `python scripts/analisar_resultados.py --doc` a partir desse arquivo. Os valores citados no texto
> foram copiados delas; nenhum resultado foi estimado ou inventado.

---

## 1. Objetivo e medidas

O objetivo é observar como o **número de transições** da Máquina de Turing cresce com o
**tamanho da palavra de entrada** $N = |w|$, e comparar esse crescimento com a análise teórica da
Etapa 3 (Seção 5), que previu $\Omega(N^2) \le T(N) \le O(N^3)$ para nomes de largura fixa.

| Medida | Papel | Como é obtida |
|---|---|---|
| Passos (transições) | **medida principal** do tempo da MT | contador `steps` do simulador; cada transição aplicada conta 1 |
| Tempo de execução (s) | medida complementar | `time.perf_counter()` em volta de `execute()`; a construção da MT fica fora da medição |
| Tamanho $N = |w|$ | variável independente | número de símbolos da palavra |
| $n$, $m$, $k$ | descrição da instância | variáveis, cláusulas e largura dos nomes |
| Resultado | conferência | ACEITA/REJEITA, comparado com a referência SCC |

O número de passos é a medida correta da complexidade de tempo **da máquina**: é exatamente a
quantidade contada na definição formal de tempo de execução de uma MT. O tempo em segundos depende
do computador, do interpretador Python e da carga do sistema; ele é apresentado para mostrar que a
simulação acompanha o número de passos.

---

## 2. Desenho experimental

### 2.1 Séries de instâncias

| Série | Famílias do gerador | Proporção SAT/UNSAT | Finalidade |
|---|---|---|---|
| `principal` | `satisfativel` (instâncias pares) e `insatisfativel` (ímpares) | 50% / 50% por construção | caso médio com proporção controlada |
| `aleatoria` | `aleatoria` com $m/n = 1$ | observada (não controlada) | instâncias puramente aleatórias, com a razão do limiar de satisfatibilidade do 2-SAT aleatório (Chvátal & Reed, 1992; Goerdt, 1996); a proporção observada está na Seção 4.7 |
| `pior_caso` | `cadeia_sat` (pares) e `cadeia_insat` (ímpares) | 50% / 50% por construção | instâncias construídas para exigir mais processamento: cadeias longas de implicação fazem cada partida propagar por quase toda a fórmula |

### 2.2 Tamanhos

Em todas as séries, $m = n$ e $m = 2, 3, \dots, 31$, o que dá **30 tamanhos de palavra diferentes**.
Os nomes têm largura fixa $k = \lceil \log_2 n \rceil$ (no mínimo 1), de modo que
$|w| = m(2k + 5)$. Os tamanhos vão de $|w| = 14$ ($m = 2$) a $|w| = 465$ ($m = 31$). Como $k$
cresce com $n$, a sequência de $|w|$ não é uma progressão aritmética: há saltos quando $k$ aumenta
($m = 3, 5, 9, 17$).

### 2.3 Instâncias × execuções

Para cada série e tamanho, são geradas **20 instâncias** independentes, e **cada instância é
executada 10 vezes**: são 200 execuções por tamanho e 6.000 por série.

- Uma **instância** é uma fórmula diferente, gerada com semente própria
  (`semente = semente_da_série × 10⁶ + m × 10³ + i`).
- Uma **execução** é rodar a MT uma vez sobre uma instância.

A MT é determinística. Por isso, as 10 execuções de uma instância dão **sempre o mesmo número de
passos**, e isso é conferido em todos os grupos (Seção 3). Repetir a execução não produz informação
nova sobre os passos: a variabilidade dos passos dentro de um tamanho vem das **20 instâncias
diferentes**, e é ela que forma as barras de erro do Gráfico 1. Já o tempo em segundos varia de uma
execução para outra (escalonamento do sistema operacional, cache, coleta de lixo). Por isso, o
tempo de cada instância é a **mediana das 10 execuções**, o que filtra execuções perturbadas, e o
tempo de cada tamanho é a média dessas medianas.

### 2.4 Limite de passos e execuções interrompidas

Cada execução usa um limite igual ao dobro de uma cota superior para o custo da máquina (Etapa 3,
Seção 5), calculada a partir de $N$, $m$ e $k$ (função `limite_teorico`). Como a MT é um decisor,
nenhuma execução correta pode alcançar esse limite. Se alguma alcançasse, seria registrada como
`INTERROMPIDA`, excluída das médias e relatada à parte.

### 2.5 Ajuste de modelos

Sobre a média de passos de cada tamanho, $T(N)$, comparam-se:

- **potência livre** $T \approx a N^b$: regressão linear de $\log T$ em $\log N$. O **expoente $b$**
  é estimado a partir dos dados, com intervalo de confiança de 95%;
- **referências com expoente fixo** $c N$, $c N^2$ e $c N^3$, ajustando só a constante $c$;
- **exponencial** $a e^{bN}$: regressão de $\log T$ em $N$.

A qualidade de cada modelo é dada pelo **erro relativo médio** (média de
$|\text{previsto} - \text{observado}| / \text{observado}$) e pelo $R^2$ em escala logarítmica.
O **expoente local** (Gráfico 4) é a inclinação de $\log T \times \log N$ em janelas de 7 tamanhos
consecutivos e mostra se o expoente muda ao longo da faixa medida.

### 2.6 Teste do modelo de custo da Etapa 3

Além de ajustar curvas genéricas, testa-se diretamente o modelo de custo da máquina. Para cada
instância, a função `contar_trabalho` calcula em Python, **sem executar a MT**, quantas chamadas da
sub-rotina a máquina fará: uma por partida ($2m$), uma por expansão ($E_s$ para cada partida $s$,
pelo Lema 4 da Etapa 2) e uma por conferência na fase 3. Em seguida, ajusta-se por mínimos
quadrados

$$T - (2N + 2) \approx \alpha \cdot C k N + \beta \cdot C N + \gamma \cdot 2m N,$$

em que $C$ é o número de chamadas. Se a análise da Etapa 3 estiver certa, esse modelo deve explicar
os passos medidos, e as constantes devem ficar próximas das contagens de varreduras previstas:
$\alpha \approx 2$ (ir à origem e varrer a fita, por bit), $\beta$ entre 5 e 6, e $\gamma \approx 4$.

### 2.7 Reprodução

```
python scripts/executar_experimentos.py      # gera resultados/dados_experimentais.csv (cerca de 1h45)
python scripts/analisar_resultados.py --doc  # gera gráficos, resumo, ajustes e as tabelas deste documento
```

As sementes fixas garantem as mesmas instâncias e os mesmos números de passos em qualquer
computador. Os tempos em segundos variam de máquina para máquina.

---

## 3. Verificações da execução

<!-- GERADO:verificacoes -->
- Execuções: **18.000** (3 séries × 30 tamanhos × 20 instâncias × 10 execuções).
- Instâncias distintas: **1.800**; tamanhos de palavra distintos por série: principal: 30, aleatoria: 30, pior_caso: 30.
- Determinismo: em **90 de 90** grupos (série × tamanho), as 10 execuções de cada instância deram exatamente o mesmo número de passos.
- Concordância com a referência (SCC): **100,00%** das execuções.
- Execuções interrompidas pelo limite de passos: **0**; a execução que mais se aproximou do limite usou 29,30% dele.
- Ambiente: Python 3.14.4, Windows-11-10.0.26300-SP0; duração total 101,7 min; concluído em 2026-11-26T21:09:36.
<!-- /GERADO:verificacoes -->

---

## 4. Resultados

### 4.1 Passos × tamanho (Gráfico 1)

![Gráfico 1](../resultados/graficos/grafico1_passos_vs_tamanho.png)

Nas três séries, a média de passos cresce de forma claramente **mais que linear**. As barras de erro
(desvio padrão entre as 20 instâncias de cada tamanho) se comportam de modo muito diferente entre as
séries:

- **pior caso:** a curva é regular e as barras são proporcionais à média;
- **principal e aleatória:** as barras são largas e a média oscila de um tamanho para o seguinte.

Como a MT é determinística, essa dispersão não é ruído de medição: ela vem das **instâncias**.
Fórmulas do mesmo tamanho podem exigir quantidades de trabalho muito diferentes (Seções 4.5 e 4.6).

### 4.2 Comparação com curvas de referência (Gráfico 2)

![Gráfico 2](../resultados/graficos/grafico2_comparacao_curvas.png)

<!-- GERADO:ajustes -->
| Série | Expoente b (T ≈ a·N^b) | IC 95% de b | R² (log) | Erro médio: c·N | c·N² | c·N³ | a·e^(bN) | a·N^b |
|---|---|---|---|---|---|---|---|---|
| principal | **2,49** | [2,43; 2,56] | 0,9961 | 274% | 42% | 33% | 105% | 10% |
| aleatoria | **2,25** | [2,19; 2,32] | 0,9940 | 186% | 23% | 53% | 93% | 14% |
| pior_caso | **2,67** | [2,63; 2,70] | 0,9990 | 386% | 62% | 20% | 126% | 6% |
<!-- /GERADO:ajustes -->

Leitura da tabela (o "erro médio" é o erro relativo médio de cada modelo sobre os 30 tamanhos):

- **Linear** e **exponencial** descrevem muito mal os dados: erros médios de 186% a 386% e de 93% a
  126%, respectivamente. No painel log-log, os pontos formam aproximadamente uma **reta**, assinatura
  de crescimento polinomial; um crescimento exponencial apareceria como uma curva cada vez mais
  íngreme nesse painel.
- A **potência livre** é o melhor modelo nas três séries ($R^2$ em escala log de 0,994 a 0,999), com
  expoentes estimados de **2,25** (aleatória), **2,49** (principal) e **2,67** (pior caso). Os três
  intervalos de confiança de 95% estão inteiramente **entre 2 e 3**.
- Entre as referências de expoente fixo, $N^2$ se ajusta melhor à série aleatória (erro de 23%) e
  $N^3$ ao pior caso (erro de 20%). Na série principal, nenhuma das duas é adequada (42% e 33%): o
  crescimento está entre elas.

### 4.3 Tempo de execução (Gráficos 3 e 5)

![Gráfico 3](../resultados/graficos/grafico3_tempo_vs_tamanho.png)

![Gráfico 5](../resultados/graficos/grafico5_tempo_vs_passos.png)

O tempo em segundos tem a mesma forma do número de passos (compare os Gráficos 1 e 3). O Gráfico 5
mostra por quê: em escala log-log, tempo e passos estão sobre uma reta de inclinação praticamente 1.
O tempo de relógio é, portanto, **proporcional** ao número de transições, com um custo de cerca de
100 nanossegundos por passo neste computador (Seção 4.7). Os poucos pontos acima da reta são
instâncias cujas execuções sofreram interferência do sistema operacional, mesmo depois de tomada a
mediana de 10 execuções.

### 4.4 Expoente local (Gráfico 4)

![Gráfico 4](../resultados/graficos/grafico4_expoente_local.png)

- **Pior caso:** o expoente local sobe de cerca de 2,5 nos menores tamanhos para cerca de **2,95**
  nos maiores, isto é, o crescimento se aproxima do **cúbico**. As quedas em torno de $|w| = 200$ a
  $250$ coincidem com a mudança da largura dos nomes de $k = 4$ para $k = 5$ (de $m = 16$ para
  $m = 17$): nesse salto, $|w|$ aumenta 47 símbolos porque os nomes ficaram mais largos, não porque
  há mais cláusulas, e o trabalho cresce menos que o tamanho.
- **Principal e aleatória:** o expoente local oscila muito (de 1,5 a 3,6 nos maiores tamanhos). Com
  dispersão tão grande entre instâncias (Seção 4.7), janelas de 7 tamanhos não bastam para
  estabilizar a estimativa. Para essas séries, o expoente global da Seção 4.2 é mais confiável que o
  local.

### 4.5 Instâncias satisfatíveis × insatisfatíveis (Gráfico 6)

![Gráfico 6](../resultados/graficos/grafico6_sat_vs_unsat.png)

As instâncias **insatisfatíveis custam mais**: na série principal, quase 10 vezes mais passos no
maior tamanho; no pior caso, cerca do dobro (Seção 4.7). A razão está na própria máquina. Numa
fórmula insatisfatível, muitos literais são condenados, e o conjunto alcançado a partir de um
literal condenado contém a cadeia de implicações que leva à contradição, que costuma ser longa. Mais
literais alcançados significa mais expansões e, portanto, mais chamadas da sub-rotina. Além disso, a
máquina não tem parada antecipada (Etapa 3, Seção 8): ela só rejeita na fase 3, depois de testar
todas as partidas. Na série aleatória, só cerca de 2% das instâncias são insatisfatíveis, e a curva
delas no Gráfico 6 é irregular porque cada ponto é a média de poucas instâncias.

### 4.6 Teste do modelo de custo (Gráfico 7)

![Gráfico 7](../resultados/graficos/grafico7_modelo_de_custo.png)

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

Este é o resultado central da análise:

1. **O modelo de custo da Etapa 3 explica os passos medidos quase exatamente.** Com só três
   constantes, a previsão erra tipicamente menos de 1% em 1.800 instâncias de tamanhos e estruturas
   muito diferentes. As constantes ajustadas estão próximas das contagens de varreduras previstas
   na Seção 2.6 ($\alpha \approx 2$, $\beta$ entre 5 e 6, $\gamma \approx 4$). Isso confirma que a análise
   de complexidade feita "no papel" descreve a máquina implementada.
2. **A diferença entre as séries está no tamanho dos conjuntos alcançados.** O número de expansões
   por partida, $E_s$, cresce linearmente com $m$ no pior caso (expoente 1,00), mais devagar na série
   principal (0,82) e mais devagar ainda na aleatória (0,64). Como $T \approx C \cdot (\alpha k + \beta)
   \cdot N$ e $C \approx 2m(1 + E_s)$, isso basta para explicar a ordem dos expoentes dos passos.
3. **Todos os expoentes observados estão dentro da faixa prevista pelo modelo para estes tamanhos.**
   O pior caso fica praticamente no limite superior da faixa.

### 4.7 Números de destaque

<!-- GERADO:destaques -->
- Série aleatória: **98%** das 600 instâncias são satisfatíveis (entre 90% e 100% por tamanho; 99% nos 10 menores tamanhos e 98% nos 10 maiores).
- Série principal, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,88**; média das insatisfatíveis / média das satisfatíveis = **9,7×**.
- Série aleatoria, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,37**.
- Série pior_caso, maior tamanho (|w| = 465): coeficiente de variação dos passos entre as 20 instâncias = **0,33**; média das insatisfatíveis / média das satisfatíveis = **2,0×**.
- Tempo × passos (todas as instâncias): correlação em escala log = **0,9997**; inclinação log-log = **1,001**; tempo por passo nas execuções com ao menos 100 mil passos: mediana **106 ns** (de 98 a 271 ns).
<!-- /GERADO:destaques -->

---

## 5. Discussão

### 5.1 Padrão de crescimento identificado

Os dados indicam crescimento **polinomial**, com expoente **entre 2 e 3**, que depende da estrutura
das instâncias:

| Série | Padrão observado |
|---|---|
| aleatória (98% satisfatíveis) | próximo do quadrático: $\approx N^{2,25}$ |
| principal (50% satisfatíveis) | intermediário: $\approx N^{2,49}$ |
| pior caso (cadeias) | próximo do cúbico: $\approx N^{2,67}$ no geral, e expoente local de cerca de 2,95 nos maiores tamanhos |

O crescimento **não é linear** nem **exponencial**: os dois modelos têm erros médios de no mínimo
93%, e os pontos ficam alinhados no gráfico log-log. Essa conclusão vem dos dados. A análise teórica
previa uma faixa ($\Omega(N^2)$ a $O(N^3)$), mas não dizia onde cada tipo de instância cairia; isso só
o experimento mostrou.

### 5.2 Complexidade teórica do 2-SAT × complexidade empírica da MT

O algoritmo de Aspvall, Plass e Tarjan (1979) resolve 2-SAT em tempo **linear**, $O(n + m)$, numa
máquina RAM. A MT deste trabalho decide o mesmo problema com crescimento entre $N^{2,25}$ e
$N^{2,67}$ nos tamanhos medidos. A diferença não é um defeito da implementação. É o preço do modelo
de computação, e o modelo de custo da Seção 4.6 permite apontar exatamente de onde ele vem:

| Operação | Máquina RAM | MT de fita única |
|---|---|---|
| Saber se duas ocorrências são da mesma variável | $O(1)$ (comparar índices) | cerca de $k$ varreduras da fita: $O(kN)$ |
| Encontrar todas as ocorrências de um literal | $O(1)$ por ocorrência (listas de adjacência) | uma comparação em paralelo: $O(kN)$, qualquer que seja o número de ocorrências |
| Achar a próxima ocorrência disparada | $O(1)$ (fila) | uma varredura: $O(N)$ |
| Guardar o conjunto alcançado | vetor de booleanos | marcas na própria fita, apagadas com mais varreduras |

Cada passo elementar do algoritmo, que custa $O(1)$ na RAM, custa uma ou mais **varreduras** da fita
na MT. Isso multiplica o custo por um fator da ordem de $N$ (ou $kN$). Além disso, a máquina calcula
a alcançabilidade separadamente a partir de **cada** ocorrência ($2m$ partidas), em vez de calcular
as componentes fortemente conexas de uma vez, como Tarjan ou Kosaraju. Essa escolha simplificou a MT
(Etapa 2, Seção 7.1), mas multiplica o trabalho por cerca de $m$.

### 5.3 Por que o pior caso medido não chega a $N^3$

A Etapa 3 previu $O(N^3)$ para o pior caso, mas o expoente global medido foi 2,67. Isso tem duas
causas, ambas visíveis nos dados:

1. **A largura dos nomes cresce com $n$.** Com $E_s \propto m$, o custo é $T \approx c\, m^2 k N$.
   Como $m = N/(2k+5)$, isso dá $T \approx c\, N^3 \cdot k/(2k+5)^2$. O fator $k/(2k+5)^2$ diminui
   lentamente quando $k$ aumenta, de modo que, assintoticamente, com $n$ proporcional a $m$, o pior
   caso é $\Theta(N^3 / \log N)$, um pouco abaixo de cúbico. Dentro de um mesmo $k$ (de $m = 17$ a
   $m = 31$, todos com $k = 5$), o fator é constante e o expoente local chega a cerca de 2,95, como
   mostra o Gráfico 4.
2. **Termos de ordem menor.** Nos tamanhos pequenos, as parcelas $\beta \cdot C N$ e $\gamma \cdot 2m N$
   ainda pesam, o que reduz a inclinação média na faixa medida.

O modelo de custo, avaliado nos mesmos 30 tamanhos, prevê um expoente aparente de 2,70 para o pior
caso teórico ($E_s = 2m$). O valor medido, 2,67, praticamente o atinge. Isso mostra que a família
`pior_caso` de fato exercita a máquina perto do seu limite.

### 5.4 Custo de simular estruturas de dados na fita

A MT não tem grafo, fila, pilha nem vetor: tudo o que um algoritmo convencional guardaria em
estruturas de dados virou **marcas sobre a própria entrada** (Etapa 3, Seção 1.1). O grafo de
implicação nunca é construído; ele é percorrido diretamente sobre o texto da fórmula. Isso economiza
espaço ($O(N)$ células) e estados, mas cada consulta a essas "estruturas" é uma varredura. O fator
$\alpha \approx 1,89$ do modelo é literalmente o número de varreduras gastas por bit de cada
comparação de nomes. Se a máquina tivesse uma segunda fita, por exemplo para manter uma fila de
ocorrências a expandir, parte dessas varreduras poderia ser evitada. Mas o resultado teria de ser
simulado numa fita única com custo até quadrático (Sipser, 2007, cap. 7), e o template exige uma
única fita.

### 5.5 Tempo de relógio

O tempo em segundos não acrescenta informação sobre a complexidade da máquina: ele é proporcional ao
número de passos, com custo quase constante por passo. Ele mede a **velocidade do simulador em
Python** neste computador. Em outro computador, ou no Colab, as curvas de tempo mudam por um fator
constante, mas mantêm a mesma forma. Por isso, a análise de complexidade se baseia nos passos.

---

## 6. Tabela comparativa: complexidade teórica × resultado empírico

| Aspecto | Complexidade teórica | Resultado empírico |
|---|---|---|
| **Tempo (algoritmo)** | 2-SAT em $O(n + m)$ numa máquina RAM (Aspvall, Plass & Tarjan, 1979) | não se aplica à MT: o modelo de fita única não tem acesso aleatório |
| **Tempo (esta MT)** | $\Omega(N^2)$ e $O(N^3)$ para nomes de largura fixa (Etapa 3, Seção 5); com $n \propto m$, o pior caso é $\Theta(N^3/\log N)$ | $T \approx N^{2,25}$ (aleatória), $N^{2,49}$ (principal), $N^{2,67}$ (pior caso); todos dentro da faixa de 1,92 a 2,70 prevista pelo modelo para $14 \le N \le 465$ |
| **Crescimento** | polinomial; o expoente depende de quantos literais cada partida alcança | polinomial, entre quadrático e cúbico; linear e exponencial rejeitados (erros médios de 93% a 386%) |
| **Modelo de custo** | $T \approx C(\alpha k + \beta)N + \gamma\, 2m N$, com $\alpha \approx 2$, $\beta \approx 5$ a 6 e $\gamma \approx 4$ varreduras | $\alpha = 1,89$, $\beta = 5,92$ e $\gamma = 4,30$; $R^2 = 0,99999$ e erro mediano de 0,5% em 1.800 instâncias |
| **Modelo computacional** | MT determinística de fita única; cada operação elementar exige varrer a fita | o tempo em segundos é proporcional aos passos (inclinação log-log 1,001; cerca de 106 ns por passo) |
| **Observações** | a teoria dá a faixa, mas não diz onde cada tipo de instância fica | as instâncias insatisfatíveis custam de 2 a 10 vezes mais; nenhuma execução foi interrompida; 100% de concordância com a referência SCC |

---

## 7. Limitações do estudo

1. **Faixa de tamanhos.** Com $N \le 465$, os termos de ordem menor ainda influenciam os expoentes
   globais, e não é possível distinguir empiricamente $N^3$ de $N^3/\log N$. O limite veio do tempo de
   simulação em Python: 18.000 execuções levaram cerca de 1h40.
2. **Razão fixa $m/n = 1$.** Outras razões entre cláusulas e variáveis, que mudariam a estrutura do
   grafo de implicação, não foram exploradas.
3. **Poucas insatisfatíveis aleatórias.** Na razão $m/n = 1$ e com $n \le 31$, quase todas as
   fórmulas aleatórias saíram satisfatíveis. O limiar $m/n = 1$ é assintótico: para $n$ finito, a
   transição ocorre numa janela de largura proporcional a $n^{-1/3}$ em torno de 1 (Bollobás et al.,
   2001). A proporção equilibrada de casos SAT e UNSAT foi garantida na série principal, por
   construção.
4. **"Pior caso" construído, não demonstrado.** A família de cadeias atingiu cerca de 75% das
   expansões máximas possíveis (46,5 de 62 por partida no maior tamanho). Ela exercita a máquina
   perto do limite, mas não é uma prova de pior caso.
5. **Tempo de relógio** medido em um único computador, com o sistema operacional em funcionamento.
   A mediana de 10 execuções reduz, mas não elimina, a interferência (pontos acima da reta no
   Gráfico 5).
6. **O teste do modelo de custo valida a análise de tempo, não a correção.** A contagem de trabalho
   usa a mesma teoria (Lema 4) que fundamenta a máquina. A correção da MT foi validada à parte, na
   Etapa 5, contra algoritmos independentes.

---

## Referências adicionais desta etapa

BOLLOBÁS, B.; BORGS, C.; CHAYES, J. T.; KIM, J. H.; WILSON, D. B. The scaling window of the 2-SAT
transition. *Random Structures & Algorithms*, v. 18, n. 3, p. 201–256, 2001.

(As demais referências estão na Etapa 2.)

---

## Apêndice — Resumo por tamanho

Tabela completa das médias por série e tamanho. Também disponível em
[`resultados/resumo_por_tamanho.csv`](../resultados/resumo_por_tamanho.csv); os dados por instância,
incluindo as contagens de trabalho do modelo de custo, estão em
[`resultados/por_instancia.csv`](../resultados/por_instancia.csv).

<!-- GERADO:resumo -->
| Série | \|w\| | n = m | k | Passos (média) | Desvio padrão | IC 95% (±) | Mín. | Máx. | Tempo médio (s) | % SAT |
|---|---|---|---|---|---|---|---|---|---|---|
| principal | 14 | 2 | 1 | 1.888 | 845 | 395 | 763 | 2.681 | 0,0002 | 50% |
| principal | 27 | 3 | 2 | 6.976 | 3.866 | 1.809 | 2.444 | 12.463 | 0,0007 | 50% |
| principal | 36 | 4 | 2 | 14.102 | 8.042 | 3.764 | 4.165 | 27.201 | 0,0015 | 50% |
| principal | 55 | 5 | 3 | 36.381 | 24.553 | 11.491 | 9.082 | 74.749 | 0,0039 | 50% |
| principal | 66 | 6 | 3 | 68.017 | 44.937 | 21.031 | 15.865 | 125.528 | 0,0069 | 50% |
| principal | 77 | 7 | 3 | 106.411 | 69.879 | 32.704 | 20.988 | 194.591 | 0,0109 | 50% |
| principal | 88 | 8 | 3 | 102.885 | 87.286 | 40.851 | 28.511 | 285.535 | 0,0105 | 50% |
| principal | 117 | 9 | 4 | 231.720 | 173.414 | 81.159 | 51.196 | 558.186 | 0,0239 | 50% |
| principal | 130 | 10 | 4 | 338.500 | 266.817 | 124.873 | 71.191 | 758.194 | 0,0370 | 50% |
| principal | 143 | 11 | 4 | 472.013 | 338.843 | 158.581 | 71.210 | 998.095 | 0,0491 | 50% |
| principal | 156 | 12 | 4 | 524.240 | 451.620 | 211.362 | 92.119 | 1.286.287 | 0,0579 | 50% |
| principal | 169 | 13 | 4 | 728.822 | 580.055 | 271.471 | 146.206 | 1.624.372 | 0,0981 | 50% |
| principal | 182 | 14 | 4 | 751.759 | 698.390 | 326.853 | 123.979 | 2.019.281 | 0,0905 | 50% |
| principal | 195 | 15 | 4 | 882.652 | 789.267 | 369.384 | 166.396 | 2.472.118 | 0,1003 | 50% |
| principal | 208 | 16 | 4 | 1.135.629 | 1.010.368 | 472.861 | 195.663 | 2.987.906 | 0,1270 | 50% |
| principal | 255 | 17 | 5 | 1.605.678 | 1.595.127 | 746.534 | 289.244 | 4.753.695 | 0,1778 | 50% |
| principal | 270 | 18 | 5 | 2.269.984 | 2.065.859 | 966.841 | 372.941 | 5.632.611 | 0,2479 | 50% |
| principal | 285 | 19 | 5 | 2.487.271 | 2.289.671 | 1.071.587 | 345.758 | 6.262.368 | 0,2794 | 50% |
| principal | 300 | 20 | 5 | 2.353.316 | 2.371.213 | 1.109.749 | 383.183 | 7.312.490 | 0,2584 | 50% |
| principal | 315 | 21 | 5 | 3.554.314 | 3.390.443 | 1.586.758 | 413.580 | 8.859.822 | 0,3857 | 50% |
| principal | 330 | 22 | 5 | 3.596.685 | 3.316.721 | 1.552.255 | 578.431 | 10.155.854 | 0,3866 | 50% |
| principal | 345 | 23 | 5 | 3.339.399 | 3.479.407 | 1.628.394 | 609.878 | 11.102.362 | 0,3607 | 50% |
| principal | 360 | 24 | 5 | 5.024.644 | 4.285.563 | 2.005.682 | 717.535 | 12.076.127 | 0,5427 | 50% |
| principal | 375 | 25 | 5 | 5.131.411 | 5.081.416 | 2.378.149 | 490.042 | 14.810.931 | 0,5473 | 50% |
| principal | 390 | 26 | 5 | 6.083.079 | 5.750.859 | 2.691.454 | 804.519 | 16.633.419 | 0,6448 | 50% |
| principal | 405 | 27 | 5 | 5.870.470 | 5.738.155 | 2.685.508 | 732.924 | 18.608.122 | 0,6329 | 50% |
| principal | 420 | 28 | 5 | 7.772.530 | 7.224.915 | 3.381.325 | 845.337 | 20.725.881 | 0,8459 | 50% |
| principal | 435 | 29 | 5 | 6.983.357 | 7.043.279 | 3.296.318 | 1.515.744 | 22.997.752 | 0,7536 | 50% |
| principal | 450 | 30 | 5 | 8.514.261 | 9.043.019 | 4.232.214 | 760.029 | 25.434.123 | 0,9262 | 50% |
| principal | 465 | 31 | 5 | 12.734.244 | 11.260.108 | 5.269.832 | 1.030.374 | 28.033.450 | 1,3805 | 50% |
| aleatoria | 14 | 2 | 1 | 1.141 | 341 | 160 | 763 | 1.699 | 0,0001 | 100% |
| aleatoria | 27 | 3 | 2 | 4.105 | 1.376 | 644 | 2.444 | 7.362 | 0,0005 | 100% |
| aleatoria | 36 | 4 | 2 | 7.753 | 2.786 | 1.304 | 4.899 | 13.457 | 0,0008 | 100% |
| aleatoria | 55 | 5 | 3 | 22.912 | 8.077 | 3.780 | 12.856 | 45.842 | 0,0024 | 100% |
| aleatoria | 66 | 6 | 3 | 32.658 | 16.843 | 7.883 | 17.507 | 77.095 | 0,0033 | 100% |
| aleatoria | 77 | 7 | 3 | 33.112 | 9.025 | 4.224 | 21.040 | 46.830 | 0,0034 | 100% |
| aleatoria | 88 | 8 | 3 | 51.033 | 27.851 | 13.034 | 24.603 | 126.933 | 0,0053 | 100% |
| aleatoria | 117 | 9 | 4 | 103.703 | 67.111 | 31.408 | 43.874 | 329.452 | 0,0109 | 100% |
| aleatoria | 130 | 10 | 4 | 161.373 | 107.513 | 50.317 | 64.323 | 462.813 | 0,0168 | 100% |
| aleatoria | 143 | 11 | 4 | 174.650 | 100.266 | 46.925 | 75.348 | 495.316 | 0,0181 | 95% |
| aleatoria | 156 | 12 | 4 | 200.573 | 92.030 | 43.071 | 88.003 | 434.953 | 0,0208 | 100% |
| aleatoria | 169 | 13 | 4 | 304.678 | 222.518 | 104.141 | 114.566 | 1.097.914 | 0,0319 | 95% |
| aleatoria | 182 | 14 | 4 | 334.925 | 241.622 | 113.081 | 124.887 | 1.182.171 | 0,0349 | 95% |
| aleatoria | 195 | 15 | 4 | 326.734 | 204.780 | 95.839 | 155.380 | 1.073.966 | 0,0334 | 100% |
| aleatoria | 208 | 16 | 4 | 503.797 | 454.112 | 212.529 | 163.523 | 2.164.807 | 0,0522 | 95% |
| aleatoria | 255 | 17 | 5 | 539.090 | 263.142 | 123.153 | 249.656 | 1.181.008 | 0,0558 | 100% |
| aleatoria | 270 | 18 | 5 | 895.563 | 1.102.280 | 515.877 | 250.347 | 4.219.478 | 0,0936 | 90% |
| aleatoria | 285 | 19 | 5 | 824.093 | 374.747 | 175.385 | 309.526 | 1.629.880 | 0,0854 | 95% |
| aleatoria | 300 | 20 | 5 | 741.117 | 335.236 | 156.894 | 365.533 | 1.699.309 | 0,0769 | 100% |
| aleatoria | 315 | 21 | 5 | 871.884 | 591.166 | 276.671 | 443.892 | 2.962.236 | 0,0918 | 100% |
| aleatoria | 330 | 22 | 5 | 1.537.120 | 1.278.450 | 598.326 | 539.119 | 6.174.716 | 0,1606 | 95% |
| aleatoria | 345 | 23 | 5 | 1.091.362 | 504.148 | 235.946 | 578.244 | 2.366.962 | 0,1129 | 100% |
| aleatoria | 360 | 24 | 5 | 1.179.912 | 380.010 | 177.848 | 503.097 | 2.118.709 | 0,1224 | 100% |
| aleatoria | 375 | 25 | 5 | 1.517.769 | 752.376 | 352.119 | 633.668 | 3.399.502 | 0,1593 | 95% |
| aleatoria | 390 | 26 | 5 | 2.269.441 | 1.377.296 | 644.587 | 897.803 | 5.671.143 | 0,2396 | 100% |
| aleatoria | 405 | 27 | 5 | 2.174.483 | 1.465.052 | 685.657 | 798.188 | 5.852.914 | 0,2311 | 95% |
| aleatoria | 420 | 28 | 5 | 1.926.618 | 801.108 | 374.926 | 783.135 | 3.502.767 | 0,2070 | 100% |
| aleatoria | 435 | 29 | 5 | 2.534.242 | 1.702.928 | 796.986 | 931.492 | 7.515.678 | 0,2715 | 95% |
| aleatoria | 450 | 30 | 5 | 2.816.134 | 1.529.959 | 716.035 | 870.339 | 6.575.447 | 0,3028 | 100% |
| aleatoria | 465 | 31 | 5 | 2.309.686 | 860.559 | 402.750 | 1.232.180 | 3.875.134 | 0,2485 | 100% |
| pior_caso | 14 | 2 | 1 | 2.190 | 504 | 236 | 1.699 | 2.681 | 0,0002 | 50% |
| pior_caso | 27 | 3 | 2 | 9.867 | 2.603 | 1.218 | 7.330 | 12.468 | 0,0011 | 50% |
| pior_caso | 36 | 4 | 2 | 21.383 | 5.949 | 2.784 | 15.585 | 27.223 | 0,0023 | 50% |
| pior_caso | 55 | 5 | 3 | 58.188 | 16.933 | 7.925 | 41.684 | 74.770 | 0,0063 | 50% |
| pior_caso | 66 | 6 | 3 | 96.967 | 28.958 | 13.552 | 68.743 | 125.432 | 0,0104 | 50% |
| pior_caso | 77 | 7 | 3 | 149.839 | 45.506 | 21.297 | 105.486 | 194.434 | 0,0161 | 50% |
| pior_caso | 88 | 8 | 3 | 219.396 | 67.574 | 31.625 | 153.533 | 285.404 | 0,0235 | 50% |
| pior_caso | 117 | 9 | 4 | 427.816 | 133.747 | 62.595 | 297.456 | 560.076 | 0,0457 | 50% |
| pior_caso | 130 | 10 | 4 | 578.888 | 182.458 | 85.392 | 401.051 | 758.358 | 0,0620 | 50% |
| pior_caso | 143 | 11 | 4 | 762.376 | 242.130 | 113.319 | 526.378 | 999.401 | 0,0814 | 50% |
| pior_caso | 156 | 12 | 4 | 981.031 | 313.242 | 146.600 | 675.721 | 1.287.397 | 0,1042 | 50% |
| pior_caso | 169 | 13 | 4 | 1.237.663 | 397.188 | 185.888 | 850.532 | 1.625.660 | 0,1300 | 50% |
| pior_caso | 182 | 14 | 4 | 1.536.137 | 495.164 | 231.741 | 1.053.511 | 2.019.852 | 0,1617 | 50% |
| pior_caso | 195 | 15 | 4 | 1.879.186 | 608.056 | 284.576 | 1.286.526 | 2.472.458 | 0,1969 | 50% |
| pior_caso | 208 | 16 | 4 | 2.270.145 | 736.878 | 344.866 | 1.551.925 | 2.988.741 | 0,2354 | 50% |
| pior_caso | 255 | 17 | 5 | 3.610.645 | 1.177.410 | 551.038 | 2.463.048 | 4.758.474 | 0,3777 | 50% |
| pior_caso | 270 | 18 | 5 | 4.266.949 | 1.395.400 | 653.060 | 2.906.883 | 5.632.855 | 0,4422 | 50% |
| pior_caso | 285 | 19 | 5 | 4.998.642 | 1.638.621 | 766.889 | 3.401.514 | 6.600.555 | 0,5235 | 50% |
| pior_caso | 300 | 20 | 5 | 5.808.944 | 1.907.187 | 892.581 | 3.950.049 | 7.674.129 | 0,6095 | 50% |
| pior_caso | 315 | 21 | 5 | 6.704.408 | 2.206.015 | 1.032.435 | 4.554.252 | 8.859.794 | 0,6980 | 50% |
| pior_caso | 330 | 22 | 5 | 7.686.692 | 2.532.925 | 1.185.432 | 5.217.903 | 10.160.541 | 0,8294 | 50% |
| pior_caso | 345 | 23 | 5 | 8.761.554 | 2.891.326 | 1.353.167 | 5.943.438 | 11.580.893 | 0,9330 | 50% |
| pior_caso | 360 | 24 | 5 | 9.934.514 | 3.283.628 | 1.536.768 | 6.734.029 | 13.138.605 | 1,0471 | 50% |
| pior_caso | 375 | 25 | 5 | 11.203.532 | 3.707.833 | 1.735.299 | 7.589.584 | 14.820.972 | 1,1871 | 50% |
| pior_caso | 390 | 26 | 5 | 12.576.985 | 4.166.882 | 1.950.138 | 8.515.611 | 16.643.620 | 1,3411 | 50% |
| pior_caso | 405 | 27 | 5 | 14.061.213 | 4.664.847 | 2.183.191 | 9.514.482 | 18.610.716 | 1,4698 | 50% |
| pior_caso | 420 | 28 | 5 | 15.658.184 | 5.200.429 | 2.433.848 | 10.589.433 | 20.730.036 | 1,6899 | 50% |
| pior_caso | 435 | 29 | 5 | 17.369.882 | 5.774.246 | 2.702.399 | 11.741.844 | 23.003.020 | 1,9255 | 50% |
| pior_caso | 450 | 30 | 5 | 19.203.829 | 6.389.742 | 2.990.457 | 12.975.879 | 25.433.545 | 2,1485 | 50% |
| pior_caso | 465 | 31 | 5 | 21.163.146 | 7.047.753 | 3.298.412 | 14.293.846 | 28.033.691 | 2,4122 | 50% |
<!-- /GERADO:resumo -->
