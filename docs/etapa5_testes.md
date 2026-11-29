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
**39 testes executados em 7.1 s — todos passaram (OK).** Falhas: 0; erros: 0. Python 3.12.0.

| Grupo de testes | Quantidade |
|---|---|
| `TestCasos` | 5 |
| `TestCodificacao` | 3 |
| `TestDefinicaoFormal` | 7 |
| `TestGerador` | 4 |
| `TestReferencia` | 5 |
| `TestSimulador` | 15 |
<!-- /GERADO:suite -->

| Grupo | O que verifica |
|---|---|
| `TestCasos` | a tabela da Seção 3 (aceitação, rejeição, inválidas), a coerência da tabela com as referências e a interpretação do resultado |
| `TestDefinicaoFormal` | propriedades da 7-upla (Σ ⊂ Γ, B ∉ Σ, F, 313 estados, fase 1 total, estados de parada sem transições); o CSV e o documento da Etapa 3 coincidem com a δ executada |
| `TestSimulador` | assinatura do template; 1 passo por transição; equivalência `step` × `execute`; fase 1 com exatamente $2|w| + 2$ passos; expansão da fita à esquerda e à direita; limite de passos (laço infinito detectado); retomada após interrupção; determinismo; histórico; as 26 letras; fita final da aceitação sem marcas; limite dos experimentos como cota válida; pior caso cúbico (anel repetido) |
| `TestCodificacao` | codificar/decodificar; erros de construção (inclusive mais de 26 variáveis); validador independente igual à expressão regular |
| `TestGerador` | reprodutibilidade; tamanho exato $5m + t$ com o parâmetro `negativos`; rótulos de construção conferidos por força bruta; parâmetros inválidos (mais de 26 variáveis) |
| `TestReferencia` | SCC × força bruta em 2.000 fórmulas; MT × força bruta em **todas** as 5.700 fórmulas de até 3 cláusulas sobre 2 variáveis e de até 2 cláusulas sobre 3 variáveis (teste exaustivo); MT × referências em instâncias pequenas e maiores; MT × referência em palavras aleatórias sobre Σ |

---

## 3. Casos de teste: entrada, esperado, obtido e justificativa

"Esperado" é a resposta correta segundo a definição de $L_{2SAT}$ (Etapa 2). "Obtido" é a resposta
da MT nesta execução, com a situação final e o número de passos. Para os casos válidos, o teste
`test_tabela_coerente_com_referencias` confirma que o esperado coincide com a SCC e com a força
bruta. Para os inválidos, confirma que o validador independente os considera malformados.

<!-- GERADO:casos -->
| ID | Entrada | Esperado | Obtido (situação, passos) | OK | Justificativa |
|---|---|---|---|---|---|
| A1 | `(a\|a)` | ACEITA | ACEITA (ACEITA, 114 passos) | ✓ | Fórmula simples: cláusula unitária a, satisfeita por a = 1. |
| A2 | `(a\|b)(-a\|c)(-b\|-c)` | ACEITA | ACEITA (ACEITA, 1993 passos) | ✓ | Várias cláusulas: a = 1, b = 0, c = 1 satisfaz todas. |
| A3 | `(a\|b)(a\|-b)(-b\|c)(c\|a)` | ACEITA | ACEITA (ACEITA, 1661 passos) | ✓ | Variáveis repetidas (a em três cláusulas): a = 1 e b = 0 satisfazem. |
| A4 | `(a\|-b)(-a\|b)` | ACEITA | ACEITA (ACEITA, 791 passos) | ✓ | Literais positivos e negativos: a ↔ b; basta a = b. |
| A5 | `(-a\|-b)(-b\|-c)(-c\|-a)` | ACEITA | ACEITA (ACEITA, 1040 passos) | ✓ | Todas as variáveis falsas satisfazem as três cláusulas. |
| A6 | `(a\|-a)` | ACEITA | ACEITA (ACEITA, 189 passos) | ✓ | Tautologia: verdadeira para qualquer valor de a. |
| A7 | `(-a\|b)(-b\|c)(-c\|d)(-d\|a)` | ACEITA | ACEITA (ACEITA, 4117 passos) | ✓ | Cadeia longa sem contradição: todas verdadeiras (ou todas falsas) satisfazem. |
| A8 | `(a\|a)(-b\|-b)` | ACEITA | ACEITA (ACEITA, 427 passos) | ✓ | Variáveis diferentes com cláusulas unitárias: a = 1 e b = 0. |
| A9 | `(z\|-z)` | ACEITA | ACEITA (ACEITA, 189 passos) | ✓ | A última letra do alfabeto, z, também é variável válida. |
| R1 | `(a\|a)(-a\|-a)` | REJEITA | REJEITA (REJEITA, 1210 passos) | ✓ | Insatisfatível: exige a = 1 e a = 0. |
| R2 | `(a\|b)(a\|-b)(-a\|b)(-a\|-b)` | REJEITA | REJEITA (REJEITA, 6798 passos) | ✓ | Contradição envolvendo variáveis: cada atribuição de (a, b) falsifica uma cláusula. |
| R3 | `(a\|b)(-a\|c)(-b\|c)(-c\|d)(-d\|-c)` | REJEITA | REJEITA (REJEITA, 12144 passos) | ✓ | Implicações contraditórias: c → d → ¬c e ¬c → ¬a → b → c. |
| R4 | `(-a\|b)(-b\|c)(-c\|-a)(a\|d)(-d\|a)` | REJEITA | REJEITA (REJEITA, 12380 passos) | ✓ | a → b → c → ¬a e ¬a → d → a: a e ¬a na mesma SCC. |
| R5 | `(a\|a)(-a\|b)(-b\|-a)` | REJEITA | REJEITA (REJEITA, 3200 passos) | ✓ | Contradição por propagação: a força b, que força ¬a. |
| R6 | `(z\|z)(-z\|-z)` | REJEITA | REJEITA (REJEITA, 1210 passos) | ✓ | Mesma contradição de R1 com a letra z. |
| I1 | `(2\|-a)` | REJEITA | REJEITA (SEM_TRANSICAO, 1 passo) | ✓ | Símbolo não permitido: '2' ∉ Σ; a fase 1 não tem transição para ele. |
| I2 | `(a\|-b)&(a\|a)` | REJEITA | REJEITA (SEM_TRANSICAO, 6 passos) | ✓ | Símbolo não permitido: '&' ∉ Σ (a conjunção é implícita). |
| I3 | `(a\|-b` | REJEITA | REJEITA (REJEITA, 6 passos) | ✓ | Codificação incompleta: a cláusula não é fechada (v6 lê B). |
| I4 | `(a\|-b)(` | REJEITA | REJEITA (REJEITA, 8 passos) | ✓ | Codificação incompleta: cláusula iniciada e não concluída (v1 lê B). |
| I5 | `a\|-b)` | REJEITA | REJEITA (REJEITA, 1 passo) | ✓ | Malformada: não começa com '(' (q0 lê 'a'). |
| I6 | `(a)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Quantidade incorreta de literais: apenas um (v3 lê ')'). |
| I7 | `(a\|-b\|c)` | REJEITA | REJEITA (REJEITA, 6 passos) | ✓ | Quantidade incorreta de literais: três (v6 lê '\|'). |
| I8 | `()` | REJEITA | REJEITA (REJEITA, 2 passos) | ✓ | Quantidade incorreta de literais: cláusula vazia (v1 lê ')'). |
| I9 | `(ab\|c)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Malformada: nome de variável com duas letras; cada variável é uma única letra (v3 lê 'b'). |
| I10 | `(-\|a)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Malformada: negação sem variável (v2 lê '\|'). |
| I11 | `(--a\|b)` | REJEITA | REJEITA (REJEITA, 3 passos) | ✓ | Malformada: negação duplicada (v2 lê '-'). |
| I12 | `(a\|-b))` | REJEITA | REJEITA (REJEITA, 7 passos) | ✓ | Malformada: ')' excedente (v7 lê ')'). |
| I13 | ε | REJEITA | REJEITA (REJEITA, 1 passo) | ✓ | Entrada vazia: pela convenção adotada, ε ∉ L2SAT (m ≥ 1); q0 lê B. |
| I14 | `(a\|-b )` | REJEITA | REJEITA (SEM_TRANSICAO, 5 passos) | ✓ | Símbolo não permitido: o espaço ∉ Σ. |
| I15 | `(a\|a)_(-a\|-a)` | ValueError | ValueError (construtor) | ✓ | O branco B não pode fazer parte da entrada: o construtor recusa a palavra. |
| I16 | `(A\|b)` | REJEITA | REJEITA (SEM_TRANSICAO, 1 passo) | ✓ | Símbolo não permitido: letra maiúscula ∉ Σ (as variáveis são só a–z). |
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
| Mutação na δ | Transições alteradas | Execuções com defeito | Detectada? |
|---|---|---|---|
| fase 3 aceita em vez de rejeitar quando ℓ e ¬ℓ são condenados | δ(f3_confere, `(df` e `\|df`) (2 transições) | 139 de 330 | sim |
| partida expandida ('e') tratada como não disparada | δ(p_fim_busca, `(e` e `\|e`) (2 transições) | 139 de 330 | sim |
| origem negada: qualquer outra letra é reconhecida como complemento | δ(c_mira_-x, y), y ≠ x (650 transições) | 98 de 330 | sim |
| origem positiva: o complemento '-x' não é procurado | δ(c_mira_+x, `-`) (26 transições) | 139 de 330 | sim |
| validação aceita cláusula com um só literal | δ(v3, `)`) (1 transição) | 1 de 330 | sim |
| ocorrência do complemento não é disparada (origem negada) | δ(c_dispara_-x, delimitador) (468 transições) | 139 de 330 | sim |
| propagação não segue para a parceira à esquerda | δ(p_busca_disparada, `\|f`) (1 transição) | 5 de 330 | sim |
| fase 3 não apaga o disparo de ocorrências não condenadas (a resposta continua correta) | δ(f3_confere, `(nf` e `\|nf`) (2 transições) | 60 de 330 | sim |
<!-- /GERADO:mutacao -->

Detectar todas as mutações mostra que os testes não passam por acaso. Cada parte da máquina
(validação, comparação de letras, propagação, conferência) é exercitada por casos capazes de revelar
um erro nela. As mutações das famílias parametrizadas (`σx` e `x`) alteram as transições de **todas** as
letras de uma vez; mutar uma só letra seria difícil de revelar, porque as instâncias geradas usam letras
embaralhadas e muitas fórmulas não contêm aquela letra.

Três mutações merecem comentário:

- "validação aceita cláusula com um só literal" só se manifesta numa entrada **malformada** (caso I6,
  escrito à mão); as instâncias geradas são sempre bem formadas.
- "propagação não segue para a parceira à esquerda" aparece em poucas execuções, porque só importa
  quando o caminho até a contradição passa por um 2º literal disparado.
- "fase 3 não apaga o disparo de ocorrências não condenadas" **não altera a resposta** (as marcas que
  sobram não afetam a decisão); ela é detectada pelo critério de fita limpa na aceitação
  (`test_fita_final_da_aceitacao_esta_limpa`), contado na última coluna como defeito.

Isso justifica manter a tabela de casos manuais e os testes de propriedades ao lado da comparação com
instâncias aleatórias: cada um cobre situações que os outros não alcançam.

---

## 6. Limitações dos testes

- A força bruta só é aplicável a fórmulas pequenas. Para fórmulas maiores, a referência é apenas o
  algoritmo SCC, que foi validado contra a força bruta nas pequenas.
- Testes, mesmo numerosos, não provam correção. A garantia de correção vem das demonstrações da
  Etapa 2 e dos invariantes da Etapa 3; os testes confirmam que a implementação corresponde a elas.
- Das 9.199 transições, 1.303 não foram exercitadas na verificação da Etapa 3 (Seção 7): são
  transições de passagem que dependem de combinações raras de letras ou que os invariantes excluem.
