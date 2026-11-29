# Implementação em Python — L2SAT

> **Etapa 4 do projeto.** Fonte da seção 3 do notebook (implementação). O código está em `src/`.

---

## 1. Organização dos módulos

| Módulo | Conteúdo | Papel |
|---|---|---|
| [`delta_l2sat.py`](../src/delta_l2sat.py) | $Q$, $\Sigma$, $\Gamma$, $\delta$, $q_0$, $B$, $F$ | a **definição formal** da máquina (Etapa 3) |
| [`maquina_turing.py`](../src/maquina_turing.py) | classe `TuringMachine` e funções de execução e exibição | o **simulador**: fita, cabeça, estado, passos |
| [`codificacao.py`](../src/codificacao.py) | codificar, decodificar, validar e exibir fórmulas | utilitários para montar entradas e relatórios |
| [`gerador_instancias.py`](../src/gerador_instancias.py) | cinco famílias de instâncias com semente | entradas para testes e experimentos |

A separação entre `delta_l2sat.py` e `maquina_turing.py` reflete a separação entre **a máquina**
(uma 7-upla, isto é, dados) e **o mecanismo que a executa** (o simulador). O simulador não contém
nenhuma lógica de 2-SAT: ele só aplica $\delta$ passo a passo. Toda a decisão sobre L2SAT acontece
nas transições.

---

## 2. A classe `TuringMachine`

### 2.1 Correspondência com o template do professor

| Exigência | Implementação |
|---|---|
| `delta: Dict[...]` como atributo de classe | `delta = definicao.DELTA`, a δ da Etapa 3 (9.199 transições). A anotação foi corrigida para `Dict[Tuple[str, str], Tuple[str, str, str]]`, porque a forma do template lança `TypeError` |
| `__init__(self, tape)` | coloca a palavra na fita e a cabeça no primeiro símbolo, em `q0` |
| `step(self)` → `keep_running` | aplica **uma** transição e retorna se a máquina continua executando |
| `execute(self, step_limit=300000)` → `(accept, steps, final_tape)` | executa até parar ou até o limite de passos |
| Nome `MaquinaTuring` (seção 3 do notebook) | `MaquinaTuring = TuringMachine` |

### 2.2 Fita infinita simulada por lista expansível

A fita é infinita nos dois sentidos, mas só a parte visitada é guardada numa lista Python:

```
posição na fita:   -1   0   1   2   3   4   5   6
lista _fita:      [#P,  (,  a,  |,  -,  b,  ),  _ , …]
                        ↑ _origem (índice da lista que corresponde à posição 0)
```

- Quando a cabeça passa do fim da lista, acrescentam-se 64 brancos à direita.
- Quando a cabeça passa do começo, inserem-se 64 brancos à esquerda e `_origem` aumenta 64. Assim,
  a posição na fita (`head = _cabeca − _origem`) continua correta.
- Acrescentar brancos em blocos, e não um por vez, evita custo de cópia a cada movimento.

### 2.3 Um passo da máquina (`step`)

1. lê o símbolo $X$ sob a cabeça;
2. consulta $\delta(q, X)$; se não houver transição, a máquina **para**;
3. escreve o símbolo $Y$, move a cabeça (`L` ou `R`) e passa ao estado $p$;
4. soma 1 ao contador de passos;
5. classifica a nova configuração (`ACEITA`, `REJEITA`, `SEM_TRANSICAO` ou `EXECUTANDO`).

### 2.4 Situações de uma execução

| `status` | Significado | `accept` |
|---|---|---|
| `ACEITA` | parou em `q_aceita` (estado de $F$) | `True` |
| `REJEITA` | parou em `q_rejeita` | `False` |
| `SEM_TRANSICAO` | parou por $\delta$ indefinida fora de $F$, o que só acontece com símbolos fora de $\Sigma$; é rejeição pela convenção formal | `False` |
| `INTERROMPIDA` | atingiu `step_limit` sem parar; **resultado indeterminado** | `False` |

Uma execução interrompida pode ser retomada: chamar `execute` de novo com um limite maior
continua de onde parou, porque a configuração é preservada.

### 2.5 Execução rápida e sua equivalência com `step`

Nos experimentos, a máquina executa milhões de passos. Chamar `step()` a cada passo custaria uma
chamada de método e várias consultas por passo. Por isso, `execute` usa um laço interno otimizado
que aplica **a mesma** $\delta$:

- $\delta$ é reorganizada uma única vez como `{estado: {símbolo: (linha do próximo estado, próximo, escrito, ±1)}}`;
- cada passo faz uma única consulta a dicionário;
- os estados de parada têm linha vazia: a consulta falha e o laço termina.

Essa versão não muda a máquina, só a velocidade de simulação. A equivalência foi conferida em 300
execuções (Seção 5), e os testes da Etapa 5 vão verificá-la de novo. Quando
`registrar_historico=True`, `execute` usa `step()` passo a passo para poder registrar cada
transição.

### 2.6 Histórico de execução

Com `TuringMachine(w, registrar_historico=True, limite_historico=K)`, os $K$ primeiros passos
ficam em `mt.historico`, cada um como
`(passo, estado, posição, lido, escrito, movimento, próximo estado)`. O histórico fica desligado
por padrão, porque guardar milhões de registros consumiria memória e tempo sem necessidade nos
experimentos.

### 2.7 Entradas fora de $\Sigma^*$

- **Símbolo fora de $\Sigma$** (como `2` ou `&`): a máquina recebe a palavra normalmente e para por
  falta de transição na fase 1 (`SEM_TRANSICAO`, rejeição).
- **Símbolo branco `_` na entrada:** o construtor lança `ValueError`. O branco marca o fim da
  entrada; se pudesse aparecer dentro dela, a máquina decidiria só o prefixo anterior a ele, o que
  não corresponde a nenhuma palavra de $\Sigma^*$.

---

## 3. Funções auxiliares

| Função | Módulo | Para que serve |
|---|---|---|
| `executar_palavra(w, step_limit)` | `maquina_turing` | executa a MT, mede o tempo e devolve um `ResultadoExecucao` |
| `interpretar_resultado(r)` | `maquina_turing` | explica o resultado; a distinção entre malformada e insatisfatível é lida na própria fita final (a fase 1 rejeita antes de escrever o marcador; a fase 3 rejeita com `#Q`) |
| `resumo_execucao(r)`, `exibir_fita(fita)`, `mt.configuracao()` | `maquina_turing` | exibem a execução, a fita e a configuração com a célula da cabeça entre colchetes |
| `codificar(φ)`, `formula_de_inteiros([[1, -2], …])` | `codificacao` | constroem $\langle\varphi\rangle$ |
| `decodificar(w)`, `validar_entrada(w)`, `eh_bem_formada(w)` | `codificacao` | validador independente, com o motivo do erro |
| `formula_para_texto(φ)`, `avaliar(φ, α)`, `tamanho_palavra(m, t)` | `codificacao` | exibição e consultas |
| `gerar_instancia(família, n, m, semente, negativos)`, `gerar_lote(…)` | `gerador_instancias` | geração reprodutível de instâncias |

O validador de `codificacao.py` **não** participa da decisão: ele serve para explicar, nos testes,
por que uma entrada deve ser rejeitada. Quem decide é a MT.

### 3.1 Famílias do gerador

| Família | Satisfatível? | Construção |
|---|---|---|
| `aleatoria` | não se sabe de antemão | cláusulas com duas variáveis distintas e sinais uniformes |
| `satisfativel` | sim | atribuição plantada α; toda cláusula falsa sob α tem um sinal corrigido |
| `insatisfativel` | não | núcleo $x_1 \to \dots \to x_r \to \neg x_1 \to y_1 \to \dots \to y_s \to x_1$, mais cláusulas de ruído |
| `cadeia_sat` | sim | anel $x_1 \to x_2 \to \dots \to x_L \to x_1$, que força propagações longas em toda partida |
| `cadeia_insat` | não | núcleo contraditório cobrindo o maior número possível de variáveis |

Nas famílias construídas, a estrutura é escondida sem alterar a satisfatibilidade: as variáveis são
renomeadas, a polaridade de cada uma é invertida com probabilidade 1/2, e a ordem das cláusulas e
dos literais é embaralhada.

**Tamanho controlado.** As variáveis são as letras `a` … `z` ($n \le 26$) e cada literal negado custa um
`-` a mais, de modo que $|w| = 5m + t$, com $t$ o número de literais negados. Com o parâmetro
`negativos`, o gerador repete a geração (com a mesma sequência pseudoaleatória) até a fórmula ter
exatamente $t$ literais negados; nos experimentos, $t = m$, e então $|w| = 6m$. Todas as instâncias de um
mesmo $(n, m)$ têm exatamente o mesmo tamanho de palavra.

**Reprodutibilidade.** Cada instância usa o seu próprio `random.Random(semente)`. A mesma
`(família, n, m, semente, negativos)` gera sempre a mesma palavra.

---

## 4. Como usar

Na linha de comando, a partir da raiz do projeto:

```
python src/maquina_turing.py "(a|-b)(b|c)"
python src/maquina_turing.py "(a|a)(-a|-a)" --historico 10
python src/maquina_turing.py "" --limite 1000
```

No Python (ou no Colab), com `src` no caminho de importação:

```python
import sys; sys.path.insert(0, "src")
from maquina_turing import TuringMachine, executar_palavra, resumo_execucao
from codificacao import formula_de_inteiros, codificar

w = codificar(formula_de_inteiros([[1, -2], [2, 1]]))   # (a ∨ ¬b) ∧ (b ∨ a)
mt = TuringMachine(w)
accept, steps, final_tape = mt.execute()
print(accept, steps, mt.status)

print(resumo_execucao(executar_palavra(w)))
```

---

## 5. Conferência realizada nesta etapa

Conferência preliminar, feita com um script descartável. Os testes automatizados oficiais são
da Etapa 5.

| Verificação | Resultado |
|---|---|
| Palavras de exemplo: satisfatível, insatisfatível, malformada, símbolo fora de Σ, ε | interpretações corretas |
| Execução interrompida por limite (100 passos) e retomada | `INTERROMPIDA` e depois `REJEITA`, com 1.210 passos, o mesmo número da execução direta |
| `step()` passo a passo × `execute()` rápido, em 300 entradas | resultado, passos, fita final, estado e cabeça idênticos |
| 750 instâncias geradas (150 por família): rótulo de construção × força bruta × MT | todos coincidem; reprodutíveis; tamanho igual a $5m + t$ |
| Velocidade da simulação (nesta máquina) | cerca de 8.2 milhões de passos por segundo; o Colab pode ser mais lento |
