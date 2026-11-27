# Fundamentação Teórica — L2SAT

> **Etapa 2 do projeto.** Este texto é a fonte das seções 1 (Introdução) e 2 (parte teórica da
> Definição Formal) do notebook. A definição formal completa da Máquina de Turing (7-upla, estados
> e função de transição) é desenvolvida na Etapa 3.

---

## 1. Introdução

### 1.1 Apresentação do problema

O **problema da satisfatibilidade booleana** (SAT) pergunta se existe uma atribuição de valores
verdade às variáveis de uma fórmula booleana que a torne verdadeira. SAT foi o primeiro problema
demonstrado NP-completo (Cook, 1971) e continua NP-completo quando as fórmulas são restritas à
forma normal conjuntiva com três literais por cláusula (3-SAT). Quando cada cláusula tem **dois**
literais, porém, o problema — chamado **2-SAT** — pode ser resolvido em tempo polinomial
(Krom, 1967; Even, Itai & Shamir, 1976) e até em tempo linear (Aspvall, Plass & Tarjan, 1979).

### 1.2 Linguagem escolhida: L2SAT

Este trabalho estuda a linguagem

$$L_{2SAT} = \{\langle \varphi \rangle \mid \varphi \text{ é uma fórmula 2-FNC satisfatível}\},$$

isto é, o conjunto das palavras que codificam fórmulas na forma normal conjuntiva com exatamente
dois literais por cláusula e que são satisfatíveis. A codificação $\langle \cdot \rangle$ é definida
na Seção 3 e a linguagem, formalmente, na Seção 4.

### 1.3 Motivação

1. **Fronteira de complexidade.** 2-SAT e 3-SAT diferem apenas no tamanho das cláusulas, mas o
   primeiro está em P e o segundo é NP-completo. 2-SAT é, portanto, um exemplo clássico de como uma
   pequena restrição sintática altera a complexidade de um problema.
2. **Custo do modelo computacional.** O melhor algoritmo conhecido para 2-SAT é linear numa máquina
   de acesso aleatório (RAM). Uma Máquina de Turing de fita única não tem acesso aleatório: cada
   consulta a uma posição distante exige deslocar a cabeça célula a célula. Implementar o decisor
   como MT permite medir esse custo de forma concreta.
3. **Aplicações.** Restrições binárias do tipo "se $a$ então $b$" aparecem, por exemplo, em
   problemas de alocação de horários (Even, Itai & Shamir, 1976).

### 1.4 Objetivos

- Definir formalmente a codificação das fórmulas 2-FNC e a linguagem $L_{2SAT}$.
- Projetar uma Máquina de Turing determinística de fita única que **decida** $L_{2SAT}$.
- Implementá-la em Python, com fita infinita simulada, contagem de passos e limite de passos.
- Validar a implementação com testes unitários e com algoritmos de referência independentes.
- Analisar empiricamente o número de transições em função do tamanho da entrada e compará-lo com a
  complexidade teórica.

### 1.5 Máquinas de Turing em breve

Adota-se a definição de Hopcroft, Motwani e Ullman (2006): uma Máquina de Turing é uma 7-upla

$$M = (Q, \Sigma, \Gamma, \delta, q_0, B, F),$$

em que $Q$ é um conjunto finito de estados; $\Sigma$ é o alfabeto de entrada; $\Gamma \supseteq \Sigma$
é o alfabeto da fita; $B \in \Gamma \setminus \Sigma$ é o símbolo branco; $q_0 \in Q$ é o estado
inicial; $F \subseteq Q$ é o conjunto de estados de aceitação; e
$\delta : Q \times \Gamma \rightharpoonup Q \times \Gamma \times \{L, R\}$ é uma função **parcial** de
transição. A fita é infinita nos dois sentidos e, inicialmente, contém a entrada $w$ cercada de
brancos, com a cabeça sobre o primeiro símbolo de $w$.

Um **passo** consiste em: ler o símbolo $X$ sob a cabeça no estado $q$; se
$\delta(q, X) = (p, Y, D)$, escrever $Y$, mover a cabeça na direção $D$ e passar ao estado $p$.
A máquina **para** quando $\delta(q, X)$ não está definida, e **aceita** se e somente se entra num
estado de $F$. Uma MT **decide** uma linguagem $L$ quando para em toda entrada $w \in \Sigma^*$,
aceitando se $w \in L$ e rejeitando caso contrário.

---

## 2. Definição do problema

### 2.1 Conceitos básicos

- **Variável booleana:** símbolo $x$ que assume valor em $\{0, 1\}$ (falso, verdadeiro).
- **Literal:** uma variável $x$ (literal positivo) ou sua negação $\neg x$ (literal negativo).
  O **complemento** de um literal é definido por $\neg(x) = \neg x$ e $\neg(\neg x) = x$.
- **Cláusula:** disjunção de literais, por exemplo $(x_1 \lor \neg x_2)$.
- **Forma Normal Conjuntiva (FNC):** conjunção de cláusulas,
  $\varphi = C_1 \land C_2 \land \dots \land C_m$.
- **k-FNC:** FNC em que toda cláusula tem exatamente $k$ literais. Neste trabalho, **2-FNC** exige
  exatamente dois literais por cláusula; uma cláusula unitária $(x)$ é escrita como $(x \lor x)$,
  o que não altera o significado, pois $x \lor x \equiv x$.
- **Atribuição:** função $\alpha$ que associa um valor em $\{0, 1\}$ a cada variável. Ela
  **satisfaz** $\varphi$ quando toda cláusula contém ao menos um literal verdadeiro sob $\alpha$.
- **Satisfatível:** $\varphi$ é satisfatível se existe ao menos uma atribuição que a satisfaz;
  caso contrário, é **insatisfatível**.

Ao longo do texto, $n$ denota o número de variáveis distintas e $m$ o número de cláusulas.

### 2.2 O que distingue 2-SAT dos demais problemas SAT

Uma cláusula binária $(a \lor b)$ é logicamente equivalente a duas implicações:

$$(a \lor b) \equiv (\neg a \rightarrow b) \land (\neg b \rightarrow a).$$

Assim, fixar o valor de um literal **força** o valor do outro, e as consequências de uma escolha
se propagam por cadeias de implicações sem nenhuma nova bifurcação. Numa cláusula ternária
$(a \lor b \lor c)$, ao contrário, tornar $a$ falso deixa apenas $(b \lor c)$: ainda há uma escolha
a fazer, e é desse ramificar que nasce a dificuldade de 3-SAT. Em termos de classes, 2-SAT está em
P e é NL-completo (Jones, Lien & Laaser, 1976), enquanto 3-SAT é NP-completo (Sipser, 2007, cap. 7).

### 2.3 Exemplos

| Fórmula | Satisfatível? | Justificativa |
|---|---|---|
| $\varphi_1 = (x_1 \lor x_2) \land (\neg x_1 \lor x_3) \land (\neg x_2 \lor \neg x_3)$ | Sim | $x_1 = 1, x_2 = 0, x_3 = 1$ satisfaz as três cláusulas (também $x_1 = 0, x_2 = 1, x_3 = 0$) |
| $\varphi_2 = (x_1 \lor x_1)$ | Sim | equivale à cláusula unitária $x_1$; basta $x_1 = 1$ |
| $\varphi_3 = (x_1 \lor x_1) \land (\neg x_1 \lor \neg x_1)$ | Não | exige $x_1 = 1$ e $x_1 = 0$ ao mesmo tempo |
| $\varphi_4 = (x_1 \lor x_2) \land (x_1 \lor \neg x_2) \land (\neg x_1 \lor x_2) \land (\neg x_1 \lor \neg x_2)$ | Não | cada uma das quatro atribuições de $(x_1, x_2)$ falsifica exatamente uma cláusula |
| $\varphi_5 = (x_1 \lor x_2) \land (\neg x_1 \lor x_3) \land (\neg x_2 \lor x_3) \land (\neg x_3 \lor x_4) \land (\neg x_4 \lor \neg x_3)$ | Não | ver abaixo |

Em $\varphi_5$ nenhuma variável aparece "obviamente" em contradição; a insatisfatibilidade surge de
uma cadeia de implicações. Das duas últimas cláusulas, $x_3 \rightarrow x_4 \rightarrow \neg x_3$,
logo $x_3 = 0$. Então $(\neg x_1 \lor x_3)$ força $x_1 = 0$ e $(\neg x_2 \lor x_3)$ força
$x_2 = 0$, o que falsifica $(x_1 \lor x_2)$.

### 2.4 Como determinar a satisfatibilidade

Testar todas as $2^n$ atribuições resolve o problema, mas em tempo exponencial. A estrutura de
implicações da Seção 2.2 permite fazer muito melhor: constrói-se um grafo dirigido cujos vértices
são os literais e cujas arestas são as implicações; a fórmula é insatisfatível exatamente quando
alguma variável $x$ e sua negação $\neg x$ se alcançam mutuamente nesse grafo (Seção 6).

Para fórmulas 2-FNC aleatórias com $n$ variáveis e $m$ cláusulas, a probabilidade de
satisfatibilidade cai abruptamente quando a razão $m/n$ ultrapassa 1, à medida que $n$ cresce
(Chvátal & Reed, 1992; Goerdt, 1996). Esse fenômeno de transição de fase será usado na Etapa 6
para gerar instâncias com mistura equilibrada de casos satisfatíveis e insatisfatíveis.

---

## 3. Codificação da entrada $\langle \varphi \rangle$

### 3.1 Alfabeto de entrada

$$\Sigma = \{\ (\ ,\ )\ ,\ |\ ,\ +\ ,\ -\ ,\ 0\ ,\ 1\ \}$$

São sete símbolos: parênteses de abertura e fechamento, barra vertical, sinais de mais e de menos,
e os dígitos binários. O branco $B$ **não** pertence a $\Sigma$.

### 3.2 Definição da codificação

Cada variável é identificada por um **nome** $u \in \{0, 1\}^+$ (palavra binária não vazia) e é
denotada $x_u$. Para uma fórmula $\varphi = C_1 \land \dots \land C_m$ com $m \geq 1$ e
$C_i = (\ell_i \lor \ell'_i)$:

$$
\begin{aligned}
\langle x_u \rangle &= +\,u, \qquad \langle \neg x_u \rangle = -\,u,\\
\langle C_i \rangle &= (\ \langle \ell_i \rangle\ |\ \langle \ell'_i \rangle\ ),\\
\langle \varphi \rangle &= \langle C_1 \rangle \langle C_2 \rangle \cdots \langle C_m \rangle.
\end{aligned}
$$

A conjunção entre cláusulas é implícita na concatenação. Para escrever fórmulas com índices
numéricos $x_1, x_2, \dots$, usa-se como nome a representação binária do índice:
$x_1 \mapsto$ `1`, $x_2 \mapsto$ `10`, $x_3 \mapsto$ `11`, $x_4 \mapsto$ `100`.

Exemplo: $\varphi_1 = (x_1 \lor x_2) \land (\neg x_1 \lor x_3) \land (\neg x_2 \lor \neg x_3)$ é
codificada como

```
(+1|+10)(-1|+11)(-10|-11)
```

### 3.3 Convenções adotadas

1. **Identidade de variáveis.** Duas ocorrências referem-se à mesma variável se e somente se seus
   nomes são **palavras idênticas**. Assim, `01` e `1` são variáveis distintas. A convenção evita
   que a máquina precise interpretar números (basta comparar palavras) e permite ao gerador de
   instâncias usar nomes de largura fixa $k$ com zeros à esquerda.
2. **Exatamente dois literais por cláusula.** Cláusulas unitárias são escritas repetindo o literal.
3. **Literais repetidos e tautologias são permitidos:** `(+1|+1)` e `(+1|-1)` são bem formadas.
4. **Ordem.** Fórmulas que diferem apenas na ordem das cláusulas ou dos literais têm codificações
   diferentes; como a satisfatibilidade não depende dessa ordem, isso não afeta a linguagem.
5. **Palavra vazia.** A codificação exige $m \geq 1$; portanto, $\varepsilon$ não é codificação de
   nenhuma fórmula e $\varepsilon \notin L_{2SAT}$.
6. **Sinal explícito.** Todo literal começa com `+` ou `-`. Isso dá a cada ocorrência de literal
   exatamente uma célula inicial, que a máquina usará para guardar marcas (Seção 7.6).

### 3.4 Palavras bem formadas

O conjunto das palavras bem formadas é a linguagem **regular**

$$\mathrm{WF} = \big(\ (\ [+-]\ [01]^+\ |\ [+-]\ [01]^+\ )\ \big)^+ ,$$

em que $[+-]$ denota um sinal e $[01]^+$ uma palavra binária não vazia (escrita de expressão
regular; a barra vertical aqui é o símbolo literal de $\Sigma$, não a alternância). A gramática é
**inequívoca**: os delimitadores `(`, a barra e `)` determinam, de modo único, onde começa e
termina cada cláusula, cada literal e cada nome. Logo, toda $w \in \mathrm{WF}$ decodifica-se em
exatamente uma fórmula, e cada fórmula tem exatamente uma codificação.

**Tamanho da palavra.** Uma cláusula com nomes $u$ e $u'$ ocupa $5 + |u| + |u'|$ símbolos. Se todos
os nomes têm a mesma largura $k$, então

$$|\langle \varphi \rangle| = m\,(2k + 5).$$

### 3.5 Autômato de validação

$\mathrm{WF}$ é reconhecida pelo autômato finito determinístico abaixo, lendo a palavra da esquerda
para a direita. Na Etapa 3, ele se torna a **fase 1** da Máquina de Turing (a máquina percorre a
entrada para a direita sem escrever nada e rejeita ao encontrar um erro).

| Estado | Significado | `(` | `+` ou `-` | `0` ou `1` | barra | `)` | fim da palavra |
|---|---|---|---|---|---|---|---|
| $v_0$ (inicial) | espera a primeira cláusula | $v_1$ | — | — | — | — | rejeita |
| $v_1$ | espera o sinal do 1º literal | — | $v_2$ | — | — | — | rejeita |
| $v_2$ | espera o 1º bit do 1º nome | — | — | $v_3$ | — | — | rejeita |
| $v_3$ | lendo o 1º nome | — | — | $v_3$ | $v_4$ | — | rejeita |
| $v_4$ | espera o sinal do 2º literal | — | $v_5$ | — | — | — | rejeita |
| $v_5$ | espera o 1º bit do 2º nome | — | — | $v_6$ | — | — | rejeita |
| $v_6$ | lendo o 2º nome | — | — | $v_6$ | — | $v_7$ | rejeita |
| $v_7$ (final) | cláusula completa | $v_1$ | — | — | — | — | **aceita** |

"—" significa transição inexistente, o que leva à rejeição. Como $v_0$ não é final, a palavra
vazia é rejeitada.

### 3.6 Papel de cada símbolo

| Símbolo | Papel sintático | Uso pela máquina |
|---|---|---|
| `(` | abre uma cláusula | início de cláusula; delimita o 1º literal à esquerda |
| `+` | sinal positivo: o literal é $x_u$ | célula inicial da ocorrência; guardará marcas |
| `-` | sinal negativo: o literal é $\neg x_u$ | idem |
| `0`, `1` | bits do nome da variável | comparados bit a bit para identificar a variável |
| barra | separa os dois literais (é o $\lor$) | permite saltar de um literal para o seu parceiro |
| `)` | fecha a cláusula | delimita o 2º literal à direita |
| $B$ (fora de $\Sigma$) | não faz parte da palavra | marca as extremidades da entrada |

### 3.7 Exemplos de palavras bem formadas

```
(+1|+1)                      φ2: cláusula unitária x1                    — satisfatível
(+1|-1)                      tautologia x1 ∨ ¬x1                         — satisfatível
(+1|+10)(-1|+11)(-10|-11)    φ1                                          — satisfatível
(+1|+1)(-1|-1)               φ3: bem formada, mas insatisfatível         — fora de L2SAT
(+01|+01)(-1|-1)             variáveis "01" e "1" são distintas          — satisfatível
(+0|-0)                      o nome "0" é válido                         — satisfatível
```

### 3.8 Exemplos de palavras malformadas

```
(vazia)            ε: a codificação exige ao menos uma cláusula        (termina em v0)
()                 cláusula sem literais                               (v1 lê ")")
(+1|-10            cláusula não fechada                                (termina em v6)
+1|-10)            falta "(" inicial                                   (v0 lê "+")
(+1)               apenas um literal                                   (v3 lê ")")
(+1|-10|+11)       três literais                                       (v6 lê a barra)
(1|-10)            literal sem sinal                                   (v1 lê "1")
(+|-1)             nome vazio                                          (v2 lê a barra)
(--1|+1)           sinal duplicado                                     (v2 lê "-")
(+1|-10))          ")" excedente                                       (v7 lê ")")
(+1|-10)(          cláusula iniciada e não concluída                   (termina em v1)
(+2|-1)            "2" não pertence a Σ
(+1|-10)&(+1|+1)   "&" não pertence a Σ
```

---

## 4. A linguagem L2SAT

### 4.1 Definição

$$L_{2SAT} = \{\, w \in \Sigma^* \mid w = \langle \varphi \rangle \text{ para alguma fórmula 2-FNC } \varphi \text{ com } m \geq 1 \text{ que é satisfatível} \,\}.$$

Vale $L_{2SAT} \subseteq \mathrm{WF} \subseteq \Sigma^*$.

### 4.2 Palavras que não pertencem à linguagem

O complemento de $L_{2SAT}$ em relação a $\Sigma^*$ é a união disjunta de dois conjuntos:

$$\Sigma^* \setminus L_{2SAT} = \underbrace{(\Sigma^* \setminus \mathrm{WF})}_{\text{malformadas (inclui } \varepsilon)} \ \cup\ \underbrace{\{\langle \varphi \rangle \mid \varphi \text{ é insatisfatível}\}}_{\text{bem formadas e insatisfatíveis}}.$$

Um decisor para $L_{2SAT}$ deve, portanto, rejeitar tanto as palavras malformadas quanto as
codificações de fórmulas insatisfatíveis, e parar em todas as entradas.

**Símbolos fora de $\Sigma$.** Pela definição, uma palavra que contém um símbolo fora de $\Sigma$
(como `2` ou `&`) não é uma entrada da máquina. Na implementação, tal palavra é tratada como
rejeitada: a função de transição não está definida para esse símbolo na fase de validação, e a
máquina para num estado que não é de aceitação.

---

## 5. Estratégias conhecidas para resolver 2-SAT

### 5.1 Força bruta
Enumera as $2^n$ atribuições e verifica cada uma em $O(m)$: tempo $O(2^n \cdot m)$. É exponencial,
mas trivialmente correta; será usada como **referência** em instâncias pequenas.

### 5.2 Resolução
A regra de resolução combina $(a \lor b)$ e $(\neg a \lor c)$ em $(b \lor c)$. Com cláusulas
binárias, o resultado também tem no máximo dois literais, e há apenas $O(n^2)$ cláusulas binárias
possíveis. Por isso, fechar o conjunto de cláusulas sob resolução termina em tempo polinomial, e a
fórmula é insatisfatível se e somente se a cláusula vazia é derivada. Krom (1967) já apresentava
um procedimento de decisão polinomial para fórmulas com disjunções binárias.

### 5.3 Retrocesso limitado (propagação unitária)
Even, Itai e Shamir (1976): escolhe-se uma variável $x$, atribui-se $x = 1$ e propagam-se as
implicações; se surgir contradição, tenta-se $x = 0$; se ambas falharem, a fórmula é
insatisfatível; caso contrário, a escolha bem-sucedida é mantida e o processo continua com as
variáveis restantes. Em 2-SAT, uma propagação sem contradição nunca precisa ser desfeita. O tempo é
$O(n \cdot m)$ na forma direta, e linear quando as duas tentativas são executadas de forma
intercalada.

### 5.4 Grafo de implicação e componentes fortemente conexas
Aspvall, Plass e Tarjan (1979): constrói-se o grafo de implicação e calculam-se suas componentes
fortemente conexas (SCC); a fórmula é insatisfatível se e somente se algum $x$ e $\neg x$ estão na
mesma componente. Com Tarjan (1972) ou Kosaraju–Sharir (Sharir, 1981), o tempo é $O(n + m)$.
Detalhes na Seção 6.

### 5.5 Passeio aleatório
Papadimitriou (1991): parte de uma atribuição qualquer e, enquanto houver cláusula falsa, inverte
um de seus literais escolhido ao acaso. Se a fórmula é satisfatível, encontra uma solução em
$O(n^2)$ passos esperados. É um algoritmo **probabilístico** com erro unilateral, inadequado para um
decisor determinístico.

### 5.6 Quadro comparativo

| Estratégia | Tempo (máquina RAM) | Adequação a uma MT de fita única |
|---|---|---|
| Força bruta | $O(2^n m)$ | simples, mas exponencial |
| Resolução | polinomial | exige gravar até $O(n^2)$ novas cláusulas e detectar repetições na fita |
| Retrocesso limitado | $O(nm)$; linear com intercalação | exige gravar e desfazer atribuições parciais |
| SCC (Tarjan/Kosaraju) | $O(n + m)$ | depende de pilha, recursão e vetores de números: muito custoso numa fita |
| Passeio aleatório | $O(n^2)$ esperado | probabilístico; não serve para decisor determinístico |
| **Alcançabilidade por marcação (escolhida)** | polinomial | **alta**: só usa varreduras e marcação de símbolos |

---

## 6. Grafo de implicação e componentes fortemente conexas

### 6.1 De cláusulas a implicações

Cada cláusula $(a \lor b)$ gera duas implicações: $\neg a \rightarrow b$ ("se $a$ for falso, $b$
tem de ser verdadeiro") e $\neg b \rightarrow a$. Para cláusulas com literal repetido,
$(a \lor a)$ gera a aresta $\neg a \rightarrow a$, que força $a = 1$.

### 6.2 Construção do grafo

O **grafo de implicação** de $\varphi$ é o grafo dirigido $G_\varphi = (V, E)$ com

$$V = \{x, \neg x \mid x \text{ é variável de } \varphi\}, \qquad E = \{(\neg a, b), (\neg b, a) \mid (a \lor b) \text{ é cláusula de } \varphi\}.$$

Ele tem $2n$ vértices e até $2m$ arestas. Escreve-se $u \rightsquigarrow v$ quando existe caminho
dirigido de $u$ a $v$ (inclusive o caminho de comprimento zero, $u \rightsquigarrow u$).

Exemplo para $\varphi_5$:

| Cláusula | Arestas geradas |
|---|---|
| $(x_1 \lor x_2)$ | $\neg x_1 \rightarrow x_2$, $\neg x_2 \rightarrow x_1$ |
| $(\neg x_1 \lor x_3)$ | $x_1 \rightarrow x_3$, $\neg x_3 \rightarrow \neg x_1$ |
| $(\neg x_2 \lor x_3)$ | $x_2 \rightarrow x_3$, $\neg x_3 \rightarrow \neg x_2$ |
| $(\neg x_3 \lor x_4)$ | $x_3 \rightarrow x_4$, $\neg x_4 \rightarrow \neg x_3$ |
| $(\neg x_4 \lor \neg x_3)$ | $x_4 \rightarrow \neg x_3$, $x_3 \rightarrow \neg x_4$ |

Há os caminhos $x_3 \rightarrow x_4 \rightarrow \neg x_3$ e
$\neg x_3 \rightarrow \neg x_1 \rightarrow x_2 \rightarrow x_3$: $x_3$ e $\neg x_3$ alcançam-se
mutuamente, o que confirma que $\varphi_5$ é insatisfatível. Em $\varphi_1$, por outro lado, as
componentes são $\{x_1, x_3, \neg x_2\}$ e $\{\neg x_1, \neg x_3, x_2\}$: nenhuma contém um literal
e seu complemento, e tornar verdadeiros os literais de qualquer uma delas produz uma das duas
atribuições satisfatórias listadas na Seção 2.3.

### 6.3 Simetria do grafo

**Lema 1 (contraposição).** $(u, v) \in E \iff (\neg v, \neg u) \in E$. Consequentemente,
$u \rightsquigarrow v \iff \neg v \rightsquigarrow \neg u$.

*Demonstração.* A cláusula $(a \lor b)$ gera exatamente o par $\neg a \rightarrow b$ e
$\neg b \rightarrow a$, e cada aresta do par é a contrapositiva da outra. Para caminhos, aplica-se o
resultado aresta a aresta, invertendo a ordem. $\square$

**Observação (arestas preservam a verdade).** Se $(u, v) \in E$ e uma atribuição satisfaz
$\varphi$ e torna $u$ verdadeiro, então torna $v$ verdadeiro: a aresta vem de uma cláusula
$(\neg u \lor v)$, cujo literal $\neg u$ é falso. Por indução, o mesmo vale para caminhos.

### 6.4 Teorema de caracterização

**Teorema (Aspvall, Plass & Tarjan, 1979).** $\varphi$ é insatisfatível se e somente se existe uma
variável $x$ tal que $x \rightsquigarrow \neg x$ e $\neg x \rightsquigarrow x$, isto é, $x$ e
$\neg x$ pertencem à mesma componente fortemente conexa de $G_\varphi$.

*Demonstração.*

($\Leftarrow$) Suponha $x \rightsquigarrow \neg x$ e $\neg x \rightsquigarrow x$, e seja $\alpha$
uma atribuição que satisfaz $\varphi$. Se $\alpha(x) = 1$, pela Observação o caminho
$x \rightsquigarrow \neg x$ torna $\neg x$ verdadeiro, absurdo. Se $\alpha(x) = 0$, então $\neg x$
é verdadeiro e o caminho $\neg x \rightsquigarrow x$ torna $x$ verdadeiro, absurdo. Logo, nenhuma
atribuição satisfaz $\varphi$.

($\Rightarrow$) Por contraposição: suponha que nenhuma variável satisfaz as duas condições. Para um
literal $\ell$, seja $R(\ell) = \{c \mid \ell \rightsquigarrow c\}$.

*Lema 2.* Se $\ell \not\rightsquigarrow \neg \ell$, então $R(\ell)$ não contém um literal e seu
complemento. De fato, se $y, \neg y \in R(\ell)$, então $\ell \rightsquigarrow \neg y$ e, pelo
Lema 1, $y \rightsquigarrow \neg \ell$; com $\ell \rightsquigarrow y$, obtém-se
$\ell \rightsquigarrow \neg \ell$, contradição.

Constrói-se uma atribuição por etapas. Enquanto houver variável $x$ sem valor, escolhe-se
$\ell \in \{x, \neg x\}$ com $\ell \not\rightsquigarrow \neg \ell$ (existe, por hipótese) e
tornam-se verdadeiros todos os literais de $R(\ell)$ (e falsos os seus complementos). Essa etapa é
consistente:

- pelo Lema 2, $R(\ell)$ não contém um par complementar;
- nenhum literal de $R(\ell)$ já é falso: se $v \in R(\ell)$ e $\neg v$ se tornou verdadeiro numa
  etapa anterior a partir de $\ell'$, então $\ell' \rightsquigarrow \neg v$ e, pelo Lema 1,
  $\neg v \rightsquigarrow \neg \ell$; logo $\neg \ell \in R(\ell')$ já teria recebido valor e $x$
  não estaria livre, contradição.

O conjunto $T$ dos literais verdadeiros é sempre fechado por arestas, pois é união de conjuntos
$R(\cdot)$, cada um fechado. Ao final, toda variável tem valor. Dada uma cláusula $(a \lor b)$, se
$a$ fosse falso, $\neg a \in T$ e, pela aresta $\neg a \rightarrow b$, $b \in T$. Logo, toda
cláusula é satisfeita. $\square$

### 6.5 Identificação das componentes fortemente conexas

- **Kosaraju–Sharir:** (1) uma busca em profundidade em $G_\varphi$ registra a ordem de término dos
  vértices; (2) uma segunda busca, no grafo transposto e em ordem decrescente de término, produz
  uma árvore por componente. Tempo $O(|V| + |E|)$ (Sharir, 1981; Cormen et al., 2009).
- **Tarjan:** uma única busca em profundidade que mantém, para cada vértice, um índice de
  descoberta e um valor *lowlink*, além de uma pilha; um vértice com índice igual ao *lowlink* é
  raiz de uma componente (Tarjan, 1972).

Com qualquer dos dois, o teste "existe $x$ com $\mathrm{scc}(x) = \mathrm{scc}(\neg x)$?" é feito em
$O(n)$ após o cálculo das componentes, e o algoritmo completo roda em $O(n + m)$, linear no tamanho
da entrada. Uma atribuição satisfatória é obtida tornando $x$ verdadeiro quando a componente de $x$
vem depois da componente de $\neg x$ na ordem topológica do grafo de componentes.

O **algoritmo de referência** deste trabalho, usado apenas para conferir as respostas da Máquina
de Turing, será o de Kosaraju–Sharir, em versão iterativa (sem recursão), complementado pela força
bruta em instâncias pequenas.

---

## 7. Estratégia escolhida para a Máquina de Turing

### 7.1 Por que não simular Tarjan ou Kosaraju na fita

Os algoritmos de SCC pressupõem acesso direto à memória (listas de adjacência), uma pilha de
recursão e vetores de números (índices, *lowlink*, ordem de término). Numa MT de fita única, cada
acesso a uma posição distante exige percorrer a fita, cada número é uma palavra que só pode ser
comparada em vaivém, e a pilha teria de ser mantida numa região da fita deslocada a cada operação.
Uma simulação fiel teria centenas de estados, tornaria a função de transição impraticável de
apresentar e verificar, e não acrescentaria nada à decisão.

Adota-se outra abordagem: a máquina **decide exatamente o critério do Teorema 6.4**, mas calcula a
alcançabilidade por **marcação iterativa**, operação que se traduz diretamente em varreduras da
fita e na troca de símbolos por versões marcadas.

### 7.2 Critério decidido

**Corolário.** $\varphi$ é satisfatível se e somente se não existe literal $\ell$ com
$\ell \rightsquigarrow \neg \ell$ e $\neg \ell \rightsquigarrow \ell$.

Diz-se que uma ocorrência de literal $\ell$ é **condenada** quando $\ell \rightsquigarrow \neg \ell$
(tornar $\ell$ verdadeiro leva a contradição).

### 7.3 Basta examinar as ocorrências presentes na fórmula

**Lema 3.** Se $\ell \rightsquigarrow \neg \ell$, então $\neg \ell$ ocorre em alguma cláusula de
$\varphi$.

*Demonstração.* Como $\ell \neq \neg \ell$, o caminho tem ao menos uma aresta. A última aresta,
$u \rightarrow \neg \ell$, provém de uma cláusula $(\neg u \lor \neg \ell)$, que contém
$\neg \ell$. $\square$

Assim, se $x$ e $\neg x$ estão na mesma componente, **ambos** ocorrem na fórmula. Para decidir o
critério, basta testar cada ocorrência de literal presente na entrada como ponto de partida.

### 7.4 O grafo já está na entrada

Não é preciso construir $G_\varphi$ na fita: cada cláusula $(a \lor b)$ escrita na entrada **é** o
par de arestas $\neg a \rightarrow b$ e $\neg b \rightarrow a$. Dada uma ocorrência $o$ de literal
$\mathrm{lit}(o)$, chama-se **parceira** $p(o)$ a outra ocorrência da mesma cláusula. A máquina
percorre o grafo diretamente sobre o texto da fórmula.

### 7.5 Representação do conjunto alcançado por marcas nas ocorrências

Fixado um literal de partida $\ell$, o conjunto $R(\ell)$ é representado indiretamente: uma
ocorrência $o$ é **disparada** quando $\neg\,\mathrm{lit}(o) \in R(\ell)$. A intuição é que, se o
complemento de $\mathrm{lit}(o)$ é verdadeiro, então $\mathrm{lit}(o)$ é falso e a cláusula de $o$
obriga a parceira $p(o)$ a ser verdadeira.

**Procedimento de propagação a partir de $\ell$:**

1. Disparar todas as ocorrências de $\neg \ell$ (isto é, $\ell$ entra em $R$).
2. Enquanto existir ocorrência $o$ disparada e ainda não expandida: marcá-la como expandida e
   disparar todas as ocorrências de $\neg\,\mathrm{lit}(p(o))$ (isto é, $\mathrm{lit}(p(o))$ entra
   em $R$).

**Lema 4.** Ao término do procedimento, uma ocorrência $o$ está disparada se e somente se
$\neg\,\mathrm{lit}(o) \in R(\ell)$.

*Demonstração.* (Só disparos justificados.) Invariante: toda ocorrência disparada $o$ satisfaz
$\neg\,\mathrm{lit}(o) \in R(\ell)$. Vale no passo 1, pois $\neg(\neg \ell) = \ell \in R(\ell)$. No
passo 2, a cláusula de $o$ é $(\mathrm{lit}(o) \lor \mathrm{lit}(p(o)))$, que fornece a aresta
$\neg\,\mathrm{lit}(o) \rightarrow \mathrm{lit}(p(o))$; logo $\mathrm{lit}(p(o)) \in R(\ell)$, e
cada nova ocorrência $o'$ disparada tem $\neg\,\mathrm{lit}(o') = \mathrm{lit}(p(o)) \in R(\ell)$.

(Todos os disparos devidos.) Mostra-se, por indução na distância de $\ell$ a $c$, que para todo
$c \in R(\ell)$ todas as ocorrências de $\neg c$ terminam disparadas. Para $c = \ell$, isso é o
passo 1. Se $c$ está a distância $d > 0$, seja $a \rightarrow c$ a última aresta de um caminho
mínimo; ela vem de uma cláusula $(\neg a \lor c)$, com uma ocorrência $q$ de $\neg a$ cuja parceira
tem literal $c$. Pela hipótese de indução, $q$ é disparada; como o procedimento só termina quando
todas as disparadas foram expandidas, $q$ foi expandida, disparando todas as ocorrências de
$\neg c$. $\square$

Se $\neg c$ não ocorre na fórmula, o literal $c$ não tem arestas de saída (elas viriam de cláusulas
contendo $\neg c$), de modo que nada se perde por ele não ter ocorrência para marcar.

**Consequência.** Seja $o_s$ a ocorrência de partida, com $\mathrm{lit}(o_s) = \ell$. Ao fim da
propagação, $o_s$ está disparada $\iff \neg \ell \in R(\ell) \iff \ell \rightsquigarrow \neg \ell$,
ou seja, $o_s$ é **condenada**. O teste não exige nenhuma estrutura extra: basta olhar a marca da
própria ocorrência de partida.

### 7.6 Descrição de alto nível do decisor

> $M$ = "Com entrada $w$:
> 1. Verifique se $w \in \mathrm{WF}$ (autômato da Seção 3.5). Se não, **rejeite**.
> 2. Para cada ocorrência $o_s$ de literal em $w$, da esquerda para a direita:
>    1. dispare todas as ocorrências de $\neg\,\mathrm{lit}(o_s)$;
>    2. enquanto houver ocorrência disparada e não expandida $o$: marque-a como expandida e dispare
>       todas as ocorrências de $\neg\,\mathrm{lit}(p(o))$;
>    3. se $o_s$ estiver disparada, rotule-a como **condenada**;
>    4. apague as marcas de disparo e expansão.
> 3. Se existirem ocorrências condenadas $o_1$ e $o_2$ com
>    $\mathrm{lit}(o_2) = \neg\,\mathrm{lit}(o_1)$, **rejeite**.
> 4. **Aceite**."

**Teorema (correção).** $M$ para em toda entrada e aceita $w$ se e somente se $w \in L_{2SAT}$.

*Demonstração.* *Parada:* a fase 1 lê cada símbolo uma vez; em cada partida, cada ocorrência é
expandida no máximo uma vez, logo há no máximo $2m$ expansões; há $2m$ partidas e um número finito
de pares na fase 3. *Correção:* se $w \notin \mathrm{WF}$, a fase 1 rejeita. Se
$w = \langle \varphi \rangle$ e $\varphi$ é insatisfatível, pelo Teorema 6.4 existe $x$ com
$x \rightsquigarrow \neg x$ e $\neg x \rightsquigarrow x$; pelo Lema 3, $x$ e $\neg x$ ocorrem na
fórmula; pelo Lema 4, suas ocorrências são condenadas e a fase 3 rejeita. Reciprocamente, se a
fase 3 rejeita, há $\ell$ com $\ell \rightsquigarrow \neg \ell$ e $\neg \ell \rightsquigarrow \ell$,
e $\varphi$ é insatisfatível pelo Teorema 6.4. Se $\varphi$ é satisfatível, a fase 3 não encontra
par e $M$ aceita. $\square$

### 7.7 Como a informação fica na fita

A máquina não usa nenhuma região auxiliar: todas as informações são marcas sobre a própria entrada.
O alfabeto da fita é $\Gamma = \Sigma \cup \{B\} \cup \{\text{versões marcadas de símbolos de } \Sigma\}$,
técnica conhecida como **múltiplas trilhas** (Hopcroft, Motwani & Ullman, 2006, cap. 8): cada
célula guarda o símbolo original e algumas marcas, e cada combinação é um símbolo distinto de
$\Gamma$. Para cada ocorrência de literal, a máquina precisa registrar:

| Informação | Valores | Duração |
|---|---|---|
| situação do teste da ocorrência | não testada / testada e não condenada / condenada | permanente |
| propagação | neutra / disparada / disparada e expandida | apagada ao fim de cada partida |
| papel na comparação de nomes | neutra / origem / candidata | apagada ao fim de cada comparação |
| bits do nome | bit ainda não comparado / bit já comparado | apagada ao fim de cada comparação |

A distribuição exata dessas marcas entre as células (sinal, delimitadores e bits) e o conjunto $Q$
de estados são definidos na Etapa 3.

### 7.8 Sub-rotina central: disparar todas as ocorrências de um literal

A operação "disparar todas as ocorrências de $\neg\,\mathrm{lit}(s)$", a partir de uma ocorrência
de origem $s$, é usada nas fases 2 e 3. Ela exige reconhecer quais ocorrências têm o mesmo nome que
$s$ e sinal oposto. Em vez de comparar a origem com uma candidata de cada vez, a máquina compara
**todas as candidatas em paralelo**:

1. marca $s$ como origem e todas as ocorrências de sinal oposto como candidatas;
2. lê o próximo bit ainda não comparado do nome de $s$, guarda-o no estado e varre a fita: em cada
   candidata, compara o primeiro bit ainda não comparado; se for igual, marca-o; se for diferente
   ou se o nome da candidata acabou, a candidata é descartada;
3. quando o nome de $s$ acaba, descarta as candidatas cujo nome ainda tem bits; as restantes têm
   nome idêntico ao de $s$ e são disparadas;
4. apaga as marcas temporárias.

A memória usada é só o estado finito (o bit lido e o sinal da origem) e as marcas na fita. O custo é
de cerca de $|u_s| + 2$ varreduras da fita, em que $|u_s|$ é o comprimento do nome da origem.

### 7.9 Uma fita ou várias

Uma MT de $k$ fitas tem função de transição
$\delta : Q \times \Gamma^k \rightharpoonup Q \times \Gamma^k \times \{L, R\}^k$. Toda MT de $k$
fitas tem uma MT de fita única equivalente; se a primeira roda em tempo $t(n) \geq n$, a segunda
pode ser construída para rodar em $O(t(n)^2)$, guardando as $k$ fitas como trilhas de uma só e
percorrendo-as a cada passo simulado (Sipser, 2007, cap. 3 e 7). Este trabalho projeta a máquina
**diretamente em fita única**, que é o modelo do template fornecido (transições indexadas por
estado e um único símbolo) e da 7-upla adotada. Assim, não há simulação entre modelos, e o custo
medido é o da própria máquina definida.

### 7.10 Custo esperado (estimativa preliminar)

Seja $N = |w|$. Cada disparo com origem $s$ custa $O((|u_s| + 2)\,N)$ passos. Numa partida, cada
ocorrência é expandida no máximo uma vez e, como $p$ é uma bijeção entre ocorrências, as origens
dos disparos são ocorrências distintas; a soma de seus custos é $O\big((\sum_s |u_s| + 4m)\,N\big) = O(N^2)$.
As buscas pela próxima ocorrência disparada somam $O(m\,N)$. Com $2m = O(N)$ partidas, o total é

$$T(N) = O(m\,N^2) = O(N^3).$$

Por outro lado, toda partida realiza ao menos um disparo. Quando os nomes têm largura fixa $k$
(como nas instâncias geradas, em que $m\,k \approx N/2$), isso já soma $\Omega(m\,k\,N) = \Omega(N^2)$
passos. A previsão teórica é, portanto, de crescimento **entre quadrático e cúbico**, conforme o
tamanho dos conjuntos alcançados em cada partida. O algoritmo de Aspvall, Plass e Tarjan, numa
máquina RAM, é $O(N)$. A diferença entre os dois limites é o custo do modelo de fita única. A
análise empírica (Etapa 6) medirá o crescimento real, sem assumir de antemão nenhum desses
expoentes. Os limites acima serão revistos na Etapa 3 com a máquina concreta.

---

## Referências

ASPVALL, B.; PLASS, M. F.; TARJAN, R. E. A linear-time algorithm for testing the truth of certain
quantified boolean formulas. *Information Processing Letters*, v. 8, n. 3, p. 121–123, 1979.

CHVÁTAL, V.; REED, B. Mick gets some (the odds are on his side). In: *Proceedings of the 33rd Annual
Symposium on Foundations of Computer Science (FOCS)*. IEEE, 1992. p. 620–627.

COOK, S. A. The complexity of theorem-proving procedures. In: *Proceedings of the 3rd Annual ACM
Symposium on Theory of Computing (STOC)*. ACM, 1971. p. 151–158.

CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Introduction to Algorithms*. 3. ed.
Cambridge, MA: MIT Press, 2009.

EVEN, S.; ITAI, A.; SHAMIR, A. On the complexity of timetable and multicommodity flow problems.
*SIAM Journal on Computing*, v. 5, n. 4, p. 691–703, 1976.

GOERDT, A. A threshold for unsatisfiability. *Journal of Computer and System Sciences*, v. 53, n. 3,
p. 469–486, 1996.

HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. *Introduction to Automata Theory, Languages, and
Computation*. 3. ed. Boston: Addison-Wesley, 2006. (Tradução brasileira da 2. ed.: *Introdução à
Teoria de Autômatos, Linguagens e Computação*. Rio de Janeiro: Elsevier, 2002.)

JONES, N. D.; LIEN, Y. E.; LAASER, W. T. New problems complete for nondeterministic log space.
*Mathematical Systems Theory*, v. 10, n. 1, p. 1–17, 1976.

KROM, M. R. The decision problem for a class of first-order formulas in which all disjunctions are
binary. *Zeitschrift für mathematische Logik und Grundlagen der Mathematik*, v. 13, p. 15–20, 1967.

PAPADIMITRIOU, C. H. On selecting a satisfying truth assignment. In: *Proceedings of the 32nd Annual
Symposium on Foundations of Computer Science (FOCS)*. IEEE, 1991. p. 163–169.

SHARIR, M. A strong-connectivity algorithm and its applications in data flow analysis.
*Computers & Mathematics with Applications*, v. 7, n. 1, p. 67–72, 1981.

SIPSER, M. *Introdução à Teoria da Computação*. Tradução da 2. ed. norte-americana. São Paulo:
Thomson Learning, 2007.

TARJAN, R. E. Depth-first search and linear graph algorithms. *SIAM Journal on Computing*, v. 1,
n. 2, p. 146–160, 1972.
