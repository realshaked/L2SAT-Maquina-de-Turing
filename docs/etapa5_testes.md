# Testes e Validação — L2SAT

> **Etapa 5 do projeto.** Fonte da seção 4 do notebook (testes). Os testes estão em
> [`tests/test_maquina_turing.py`](../tests/test_maquina_turing.py) e o algoritmo de referência em
> [`src/algoritmo_referencia.py`](../src/algoritmo_referencia.py). As tabelas marcadas como
> *geradas* contêm os resultados **obtidos** na última execução de
> `python scripts/gerar_relatorio_testes.py`.

---

## 1. Estratégia de validação

A correção da máquina é verificada por três caminhos independentes:

1. **Casos escolhidos à mão** (Seção 3): cada um com entrada, resultado esperado e justificativa,
   cobrindo aceitação, rejeição e entradas inválidas.
2. **Comparação com algoritmos convencionais** (Seção 4): a MT é executada sobre milhares de
   instâncias e sua resposta é comparada com a de dois algoritmos que não compartilham código com
   ela:
   - **SCC (Kosaraju–Sharir)**: grafo de implicação e componentes fortemente conexas, em
     $O(n + m)$;
   - **força bruta**: testa as $2^n$ atribuições, para fórmulas com até 12 variáveis.

   A própria referência SCC é conferida contra a força bruta, e toda atribuição que ela produz é
   verificada na fórmula.
3. **Teste de mutação** (Seção 5): erros são introduzidos de propósito na $\delta$ para confirmar
   que os testes são capazes de detectá-los.

Os algoritmos de referência **não participam da decisão**: a MT é executada em todos os casos, e a
referência serve apenas para dizer qual deveria ser a resposta.

---

## 2. Resumo da execução da suíte

Comando: `python -m unittest discover -s tests -v`

<!-- GERADO:suite -->
**33 testes executados em 15.4 s — todos passaram (OK).** Falhas: 0; erros: 0. Python 3.14.4.

| Grupo de testes | Quantidade |
|---|---|
| `TestCasos` | 5 |
| `TestCodificacao` | 3 |
| `TestDefinicaoFormal` | 7 |
| `TestGerador` | 3 |
| `TestReferencia` | 4 |
| `TestSimulador` | 11 |
<!-- /GERADO:suite -->

| Grupo | O que verifica |
|---|---|
| `TestCasos` | a tabela da Seção 3 (aceitação, rejeição, inválidas), a coerência da tabela com as referências e a interpretação do resultado |
| `TestDefinicaoFormal` | propriedades da 7-upla (Σ ⊂ Γ, B ∉ Σ, F, 51 estados, fase 1 total, estados de parada sem transições); o CSV e o documento da Etapa 3 coincidem com a δ executada |
| `TestSimulador` | assinatura do template; 1 passo por transição; equivalência `step` × `execute`; fase 1 com exatamente $2|w| + 2$ passos; expansão da fita à esquerda e à direita; limite de passos (laço infinito detectado); retomada após interrupção; determinismo; histórico |
| `TestCodificacao` | codificar/decodificar; erros de construção; validador independente igual à expressão regular |
| `TestGerador` | reprodutibilidade; tamanho exato $m(2k+5)$; rótulos de construção conferidos por força bruta |
| `TestReferencia` | SCC × força bruta em 2.000 fórmulas; MT × referências em instâncias pequenas e maiores; MT × referência em palavras aleatórias sobre Σ |

---

## 3. Casos de teste: entrada, esperado, obtido e justificativa

"Esperado" é a resposta correta segundo a definição de $L_{2SAT}$ (Etapa 2). "Obtido" é a resposta
da MT nesta execução, com a situação final e o número de passos. Para os casos válidos, o teste
`test_tabela_coerente_com_referencias` confirma que o esperado coincide com a SCC e com a força
bruta. Para os inválidos, confirma que o validador independente os considera malformados.

<!-- GERADO:casos -->
| ID | Entrada | Esperado | Obtido (situação, passos) | OK | Justificativa |
|---|---|---|---|---|---|
| A1 | `(+1\|+1)` | ACEITA | ACEITA (ACEITA, 230 passos) | ✓ | Fórmula simples: cláusula unitária x1, satisfeita por x1 = 1. |
| A2 | `(+1\|+10)(-1\|+11)(-10\|-11)` | ACEITA | ACEITA (ACEITA, 6412 passos) | ✓ | Várias cláusulas: x1 = 1, x2 = 0, x3 = 1 satisfaz todas. |
| A3 | `(+1\|+10)(+1\|-10)(-10\|+11)(+11\|+1)` | ACEITA | ACEITA (ACEITA, 4698 passos) | ✓ | Variáveis repetidas (x1 em três cláusulas): x1 = 1 e x2 = 0 satisfazem. |
| A4 | `(+1\|-10)(-1\|+10)` | ACEITA | ACEITA (ACEITA, 2161 passos) | ✓ | Literais positivos e negativos: x1 ↔ x2; basta x1 = x2. |
| A5 | `(-1\|-10)(-10\|-11)(-11\|-1)` | ACEITA | ACEITA (ACEITA, 2116 passos) | ✓ | Todas as variáveis falsas satisfazem as três cláusulas. |
| A6 | `(+1\|-1)` | ACEITA | ACEITA (ACEITA, 360 passos) | ✓ | Tautologia: verdadeira para qualquer valor de x1. |
| A7 | `(-1\|+10)(-10\|+11)(-11\|+100)(-100\|+1)` | ACEITA | ACEITA (ACEITA, 15765 passos) | ✓ | Cadeia longa sem contradição: todas verdadeiras (ou todas falsas) satisfazem. |
| A8 | `(+01\|+01)(-1\|-1)` | ACEITA | ACEITA (ACEITA, 959 passos) | ✓ | Nomes '01' e '1' são variáveis distintas (convenção da Etapa 2). |
| A9 | `(+0\|-0)` | ACEITA | ACEITA (ACEITA, 360 passos) | ✓ | O nome '0' é válido. |
| R1 | `(+1\|+1)(-1\|-1)` | REJEITA | REJEITA (REJEITA, 2681 passos) | ✓ | Insatisfatível: exige x1 = 1 e x1 = 0. |
| R2 | `(+1\|+10)(+1\|-10)(-1\|+10)(-1\|-10)` | REJEITA | REJEITA (REJEITA, 21782 passos) | ✓ | Contradição envolvendo variáveis: cada atribuição de (x1, x2) falsifica uma cláusula. |
| R3 | `(+1\|+10)(-1\|+11)(-10\|+11)(-11\|+100)(-100\|-11)` | REJEITA | REJEITA (REJEITA, 50906 passos) | ✓ | Implicações contraditórias: x3 → x4 → ¬x3 e ¬x3 → ¬x1 → x2 → x3. |
| R4 | `(-1\|+10)(-10\|+11)(-11\|-1)(+1\|+100)(-100\|+1)` | REJEITA | REJEITA (REJEITA, 46991 passos) | ✓ | x1 → x2 → x3 → ¬x1 e ¬x1 → x4 → x1: x1 e ¬x1 na mesma SCC. |
| R5 | `(+1\|+1)(-1\|+10)(-10\|-1)` | REJEITA | REJEITA (REJEITA, 9211 passos) | ✓ | Contradição por propagação: x1 força x2, que força ¬x1. |
| R6 | `(+01\|+01)(-01\|-01)` | REJEITA | REJEITA (REJEITA, 4267 passos) | ✓ | Mesma contradição de R1 com nome de dois bits. |
| I1 | `(+2\|-1)` | REJEITA | REJEITA (SEM_TRANSICAO, 2 passos) | ✓ | Símbolo não permitido: '2' ∉ Σ; a fase 1 não tem transição para ele. |
| I2 | `(+1\|-10)&(+1\|+1)` | REJEITA | REJEITA (SEM_TRANSICAO, 8 passos) | ✓ | Símbolo não permitido: '&' ∉ Σ (a conjunção é implícita). |
| I3 | `(+1\|-10` | REJEITA | REJEITA (REJEITA, 8 passos) | ✓ | Codificação incompleta: a cláusula não é fechada (v6 lê B). |
| I4 | `(+1\|-10)(` | REJEITA | REJEITA (REJEITA, 10 passos) | ✓ | Codificação incompleta: cláusula iniciada e não concluída (v1 lê B). |
| I5 | `+1\|-10)` | REJEITA | REJEITA (REJEITA, 1 passo) | ✓ | Malformada: não começa com '(' (q0 lê '+'). |
| I6 | `(+1)` | REJEITA | REJEITA (REJEITA, 4 passos) | ✓ | Quantidade incorreta de literais: apenas um (v3 lê ')'). |
| I7 | `(+1\|-10\|+11)` | REJEITA | REJEITA (REJEITA, 8 passos) | ✓ | Quantidade incorreta de literais: três (v6 lê '\|'). |
| I8 | `()` | REJEITA | REJEITA (REJEITA, 2 passos) | ✓ | Quantidade incorreta de literais: cláusula vazia (v1 lê ')'). |
| I9 | `(1\|-10)` | REJEITA | REJEITA (REJEITA, 2 passos) | ✓ | Malformada: literal sem sinal (v1 lê '1'). |
| I10 | `(+\|-1)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Malformada: nome de variável vazio (v2 lê '\|'). |
| I11 | `(--1\|+1)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Malformada: sinal duplicado (v2 lê '-'). |
| I12 | `(+1\|-10))` | REJEITA | REJEITA (REJEITA, 9 passos) | ✓ | Malformada: ')' excedente (v7 lê ')'). |
| I13 | ε | REJEITA | REJEITA (REJEITA, 1 passo) | ✓ | Entrada vazia: pela convenção adotada, ε ∉ L2SAT (m ≥ 1); q0 lê B. |
| I14 | `(+1\|-1 0)` | REJEITA | REJEITA (SEM_TRANSICAO, 6 passos) | ✓ | Símbolo não permitido: o espaço ∉ Σ. |
| I15 | `(+1\|+1)_(-1\|-1)` | ValueError | ValueError (construtor) | ✓ | O branco B não pode fazer parte da entrada: o construtor recusa a palavra. |
<!-- /GERADO:casos -->

Observações:

- Os casos I1, I2 e I14 terminam em `SEM_TRANSICAO`: o símbolo fora de $\Sigma$ não tem transição
  na fase 1, e a máquina para fora de $F$ (rejeição, Etapa 3, Seção 3.4).
- O caso I15 é recusado pelo construtor, porque o branco não pode fazer parte de uma palavra de
  entrada (Etapa 4, Seção 2.7).
- Nos casos inválidos, o número de passos é pequeno: a fase 1 rejeita ao primeiro símbolo
  inesperado.

---

## 4. Comparação com o algoritmo de referência

Para cada família do gerador, 200 instâncias com 1 a 12 variáveis e 2 a 16 cláusulas, e mais 1.000
palavras aleatórias sobre Σ:

<!-- GERADO:comparacao -->
| Família | Instâncias | Satisfatíveis (ref.) | MT concorda com SCC | Com força bruta também | Interrompidas |
|---|---|---|---|---|---|
| `aleatoria` | 200 | 148 | 200 | 200 | 0 |
| `satisfativel` | 200 | 200 | 200 | 200 | 0 |
| `insatisfativel` | 200 | 0 | 200 | 200 | 0 |
| `cadeia_sat` | 200 | 200 | 200 | 200 | 0 |
| `cadeia_insat` | 200 | 0 | 200 | 200 | 0 |
| palavras aleatórias sobre Σ | 1000 | 0 (e 1000 malformadas) | 1000 | — | 0 |

**Total: 2000 de 2000 execuções concordam com a referência.**
<!-- /GERADO:comparacao -->

A coluna "com força bruta também" conta as execuções em que a força bruta foi aplicada (até 12
variáveis) e também concordou.

---

## 5. Teste de mutação

Cada linha altera **uma única** transição da $\delta$ e executa a máquina alterada sobre os casos
da Seção 3 e 300 instâncias geradas. Uma mutação é detectada quando ao menos uma resposta difere da
referência.

<!-- GERADO:mutacao -->
| Mutação na δ | Transição alterada | Execuções com resposta errada | Detectada? |
|---|---|---|---|
| fase 3 aceita em vez de rejeitar quando ℓ e ¬ℓ são condenados | δ(f3_confere_d, `+f`) | 63 de 329 | sim |
| partida expandida ('e') tratada como não disparada | δ(p_fim_le, `+e`) | 139 de 329 | sim |
| comparação de nomes trata bit 1 como igual a 0 | δ(c_compara_0, `1`) | 96 de 329 | sim |
| candidata de nome mais longo não é descartada | δ(c_confere_final, `0`) | 1 de 329 | sim |
| validação aceita cláusula com um só literal | δ(v3, `)`) | 1 de 329 | sim |
| sobrevivente da comparação não é disparada | δ(c_aplica, `-c`) | 139 de 329 | sim |
| propagação não segue para a parceira à esquerda | δ(p_qual_literal, `\|`) | 144 de 329 | sim |
<!-- /GERADO:mutacao -->

Detectar todas as mutações mostra que os testes não passam por acaso. Cada parte da máquina
(validação, comparação de nomes, propagação, conferência) é exercitada por casos capazes de revelar
um erro nela.

Duas mutações foram reveladas por um único caso cada, e esse caso foi escrito à mão:

- "candidata de nome mais longo não é descartada" só se manifesta quando há nomes de
  **comprimentos diferentes**, como `1` e `10` (caso A2). As instâncias geradas usam nomes de
  largura fixa e nunca exercitam essa situação.
- "validação aceita cláusula com um só literal" só se manifesta numa entrada **malformada** (caso
  I6). As instâncias geradas são sempre bem formadas.

Isso justifica manter a tabela de casos manuais ao lado da comparação com instâncias aleatórias:
cada uma cobre situações que a outra não alcança.

---

## 6. Limitações dos testes

- A força bruta só é aplicável a fórmulas pequenas. Para fórmulas maiores, a referência é apenas o
  algoritmo SCC, que foi validado contra a força bruta nas pequenas.
- Testes, mesmo numerosos, não provam correção. A garantia de correção vem das demonstrações da
  Etapa 2 e dos invariantes da Etapa 3; os testes confirmam que a implementação corresponde a elas.
- As 132 transições de passagem nunca exercitadas (Etapa 3, Seção 7) não são cobertas, por serem
  inalcançáveis pelos invariantes.
