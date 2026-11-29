# Definição Formal da Máquina de Turing — L2SAT

> **Etapa 3 do projeto.** Fonte da seção 2 do notebook (definição formal). A 7-upla está escrita
> como dados em [`src/delta_l2sat.py`](../src/delta_l2sat.py); as tabelas marcadas como *geradas*
> foram produzidas a partir desse arquivo por `python scripts/atualizar_tabelas_delta.py` e,
> portanto, coincidem com a máquina executada. A função de transição completa, uma linha por
> transição, está em [`docs/delta_l2sat_completa.csv`](delta_l2sat_completa.csv).

---

## 1. Descrição de alto nível

A máquina $M$ implementa o decisor da Etapa 2 (Seção 7.6) numa **única fita**, sem região
auxiliar: todas as informações são marcas escritas sobre a própria entrada. Ela opera em três
fases e usa uma sub-rotina central.

> $M$ = "Com entrada $w$:
> 1. **Validação.** Percorra $w$ da esquerda para a direita simulando o autômato de validação. Se
>    $w$ for malformada, **rejeite**. Caso contrário, volte ao início e escreva o marcador `#P` na
>    célula em branco imediatamente à esquerda da entrada.
> 2. **Propagação.** Enquanto houver ocorrência de literal não testada, tome a primeira delas,
>    $o_s$, com literal $\ell$:
>    1. leia o literal $\ell$ e execute a sub-rotina, que **dispara** todas as ocorrências de
>       $\neg \ell$;
>    2. enquanto houver ocorrência disparada e não expandida $o$: marque-a como expandida, leia o
>       literal de sua parceira $p(o)$ e execute a sub-rotina, que dispara todas as ocorrências de
>       $\neg\,\mathrm{lit}(p(o))$;
>    3. se $o_s$ estiver disparada, grave nela **condenada**; senão, **testada**;
>    4. apague todas as marcas de disparo e expansão.
> 3. **Conferência.** Troque `#P` por `#Q`. Para cada ocorrência condenada $o$: leia seu literal e
>    execute a sub-rotina, que dispara as ocorrências de $\neg\,\mathrm{lit}(o)$; se alguma
>    ocorrência disparada também for condenada, **rejeite**; senão, apague os disparos e grave $o$
>    como testada.
> 4. **Aceite**."

**Sub-rotina "dispara o complemento da origem".** Chamada com a cabeça logo à direita do delimitador
da ocorrência de origem, cujo literal tem sinal $\sigma$ (negado ou não) e letra $x$:

1. lê o literal (se a célula é `-`, o sinal é negativo e a letra vem a seguir) e guarda o par
   $(\sigma, x)$ no estado: $2 \times 26 = 52$ possibilidades;
2. volta ao marcador do início da fita, levando o par no estado;
3. varre a fita para a direita, uma só vez; em cada delimitador, olha o literal que vem depois dele: se
   tem a letra $x$ e o sinal oposto a $\sigma$, volta ao delimitador, grava nele a marca de disparo (se
   ainda neutra) e continua a varredura;
4. ao chegar ao branco, volta ao marcador, retornando à fase 2 se ele for `#P` e à fase 3 se for `#Q`.

O marcador funciona, ao mesmo tempo, como **delimitador esquerdo** da fita e como **endereço de
retorno** da sub-rotina. Isso evita duplicar os estados da sub-rotina para cada ponto de chamada.

### 1.1 Organização da fita

A cláusula $(a \lor \neg b)$, codificada `(a|-b)`, ocupa 6 células:

| Célula | `(` | `a` | `\|` | `-` | `b` | `)` |
|---|---|---|---|---|---|---|
| Papel | delimitador do 1º literal | letra do 1º literal | delimitador do 2º literal | negação do 2º literal | letra do 2º literal | fim |
| Marcas guardadas | situação do teste (`n`, `d`) e propagação (`f`, `e`) | — | situação do teste e propagação | — | — | — |

Assim, cada ocorrência de literal tem **uma** célula de controle: o delimitador que a precede guarda a
situação permanente do teste e a propagação temporária. As letras, o `-` e o `)` nunca mudam. Cada
combinação de delimitador e marcas é um símbolo distinto de $\Gamma$ (técnica de múltiplas trilhas). Por
exemplo, `|df` é o separador de uma ocorrência condenada e disparada. As marcas não ficam na letra nem
no `-` porque um literal positivo não tem célula de sinal.

### 1.2 Exemplo de execução

Instantâneos reais da fita, extraídos da execução de $M$ (a fita está no início de cada fase ou no fim
de cada partida):

```
entrada (a|a)(-a|-a)             ≡ (a ∨ a) ∧ (¬a ∨ ¬a)              — insatisfatível
passo    26  p_busca_teste      #P ( a | a ) ( - a | - a )             fim da fase 1
passo   259  p_fim_volta        #P (e a |e a ) (e - a |e - a )         ponto fixo da 1ª partida
passo   298  p_busca_teste      #P (d a | a ) ( - a | - a )            1ª ocorrência condenada
passo  1140  p_busca_teste      #P (d a |d a ) (d - a |d - a )         todas condenadas
passo  1204  f3_confere         #Q (d a |d a ) (df - a |df - a )       ¬a disparada a partir de a
passo  1210  q_rejeita                                                 ¬a também condenada: rejeita

entrada (a|-b)(b|a)              ≡ (a ∨ ¬b) ∧ (b ∨ a)                — satisfatível
passo    24  p_busca_teste      #P ( a | - b ) ( b | a )
passo   192  p_fim_volta        #P (n a | - b ) (e b | a )             partida -b alcança b e para
passo   442  p_busca_teste      #P (n a |n - b ) (n b |n a )           nenhuma condenada
passo   478  q_aceita
```

---

## 2. A 7-upla $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$

<!-- GERADO:resumo -->
**|Q| = 313 estados, |Σ| = 30, |Γ| = 49, |δ| = 9199 transições, 76 regras compactas.** Verificação estrutural: OK.
<!-- /GERADO:resumo -->

| Componente | Definição |
|---|---|
| $Q$ | 313 estados, em 34 famílias, descritos na Seção 2.1 |
| $\Sigma$ | `(` `)` `\|` `-` e as letras `a` … `z` (30 símbolos) |
| $\Gamma$ | $\Sigma$ ∪ {delimitadores marcados} ∪ {`#P`, `#Q`} ∪ {B}, com 49 símbolos (Seção 2.2) |
| $\delta$ | função parcial $Q \times \Gamma \rightharpoonup Q \times \Gamma \times \{L, R\}$ (Seção 2.3) |
| $q_0$ | `q0` |
| $B$ | `_` (sublinhado), o símbolo branco; $B \in \Gamma \setminus \Sigma$ |
| $F$ | {`q_aceita`} |

O estado `q_rejeita` pertence a $Q \setminus F$ e não tem transições. Parar nele, ou em qualquer
configuração sem transição definida, significa rejeitar (convenção de Hopcroft, Motwani e Ullman).

### 2.1 Estados ($Q$)

Os estados com sufixo `σx` representam 52 estados cada (um para cada sinal $\sigma \in \{+, -\}$ e cada
letra $x$), e os com sufixo `x` representam 26 (um por letra): é a técnica de armazenamento no estado,
em que o controle finito guarda o literal de origem. Por exemplo, `c_carrega_σx` corresponde a
`c_carrega_+a`, `c_carrega_-a`, …, `c_carrega_-z`. Com isso, as 34 linhas da tabela correspondem aos
313 estados de $Q$: 27 estados simples, 4 famílias de 52 estados e 3 famílias de 26.

<!-- GERADO:estados -->
| Estado | Fase | Finalidade | Quando é acessado | Quando sai (transição) |
|---|---|---|---|---|
| `q0` | 1 Validação | Estado inicial; espera o '(' da primeira cláusula. | Início da computação, cabeça na primeira célula da entrada. | '(' → v1. Qualquer outro símbolo, ou branco (entrada vazia) → q_rejeita. |
| `v1` | 1 Validação | Espera o 1º literal: '-' (negado) ou uma letra. | Após ler '('. | '-' → v2. Letra → v3. Outro → q_rejeita. |
| `v2` | 1 Validação | Espera a letra do 1º literal, depois do '-'. | Após o '-' do 1º literal. | Letra → v3. Outro → q_rejeita. |
| `v3` | 1 Validação | 1º literal completo; espera a barra. | Após a letra do 1º literal. | '\|' → v4. Outro → q_rejeita. |
| `v4` | 1 Validação | Espera o 2º literal: '-' ou uma letra. | Após '\|'. | '-' → v5. Letra → v6. Outro → q_rejeita. |
| `v5` | 1 Validação | Espera a letra do 2º literal, depois do '-'. | Após o '-' do 2º literal. | Letra → v6. Outro → q_rejeita. |
| `v6` | 1 Validação | 2º literal completo; espera ')'. | Após a letra do 2º literal. | ')' → v7. Outro → q_rejeita. |
| `v7` | 1 Validação | Cláusula completa (estado final do autômato de validação). | Após ')'. | '(' → v1. Branco → v_retorna (entrada bem formada). Outro → q_rejeita. |
| `v_retorna` | 1 Validação | Volta ao início e escreve o marcador '#P' no branco à esquerda da entrada. | Entrada bem formada (v7 leu o branco final). | Ao ler o branco à esquerda: escreve '#P' → p_busca_teste. |
| `p_busca_teste` | 2 Propagação | Procura a próxima ocorrência não testada (delimitador '(' ou '\|' sem marcas). | Após escrever '#P' ou após limpar as marcas de uma partida. | Delimitador não testado → c_le. Branco → p_inicia_fase3. |
| `p_busca_disparada` | 2 Propagação | Procura um delimitador com a marca de disparo 'f' (ocorrência disparada e ainda não expandida). | Retorno da sub-rotina com marcador '#P'. | Encontrou: troca 'f' por 'e' (expandida); '(' → p_vai_barra, '\|' → p_parceira_esq. Branco → p_fim_volta (ponto fixo). |
| `p_vai_barra` | 2 Propagação | Anda para a direita sobre o 1º literal até a '\|' da cláusula. | A ocorrência expandida é o 1º literal (a parceira é o 2º). | '\|' (com qualquer marca) → c_le, que lê o 2º literal. |
| `p_parceira_esq` | 2 Propagação | Lê a letra do 1º literal, logo à esquerda da '\|'. | A ocorrência expandida é o 2º literal (a parceira é o 1º). | Letra x → p_esq_x. |
| `p_esq_x` | 2 Propagação | Guarda a letra x e olha a célula anterior: '-' indica literal negado; '(' indica positivo. | Após p_parceira_esq. | '-' → c_carrega_-x. '(' (com qualquer marca) → c_carrega_+x. |
| `p_fim_volta` | 2 Propagação | Ponto fixo atingido; volta ao marcador. | p_busca_disparada leu o branco. | Ao ler '#P' → p_fim_busca. |
| `p_fim_busca` | 2 Propagação | Procura a ocorrência de partida (primeiro delimitador com teste vazio) e lê a sua marca de disparo: disparada significa ℓ ⇝ ¬ℓ. | Após voltar ao marcador. | Disparada ('f' ou 'e'): grava 'd' (condenada). Neutra: grava 'n'. → p_limpa_dir. |
| `p_limpa_dir` | 2 Propagação | Apaga as marcas de disparo ('f', 'e') à direita. | Após gravar o resultado da partida. | Ao ler o branco → p_limpa_esq. |
| `p_limpa_esq` | 2 Propagação | Apaga as marcas de disparo à esquerda. | Após p_limpa_dir. | Ao ler '#P' → p_busca_teste. |
| `p_inicia_fase3` | 2 Propagação | Todas as ocorrências foram testadas; troca '#P' por '#Q'. | p_busca_teste leu o branco. | Ao ler '#P': escreve '#Q' → f3_busca_condenada. |
| `c_le` | Sub-rotina | Lê o literal que começa na célula à direita de um delimitador: letra (positivo) ou '-' (negado). | Depois que p_busca_teste, p_vai_barra ou f3_busca_condenada chegam ao delimitador. | Letra x → c_carrega_+x. '-' → c_le_neg. |
| `c_le_neg` | Sub-rotina | Lê a letra de um literal negado. | Após o '-'. | Letra x → c_carrega_-x. |
| `c_carrega_σx` | Sub-rotina | Leva o literal de origem (sinal σ e letra x, guardados no estado) até o marcador. | Após ler o literal de origem (c_le, c_le_neg, p_esq_x). | Ao ler o marcador → c_varre_σx. |
| `c_varre_σx` | Sub-rotina | Varre a fita para a direita procurando ocorrências do literal complementar (sinal oposto a σ, letra x). | Logo após o marcador, ou depois de disparar uma ocorrência. | Delimitador → c_mira_σx. Branco → c_volta_fim. |
| `c_mira_σx` | Sub-rotina | Olha o 1º símbolo do literal depois do delimitador. Se σ = '-', o complemento é a letra x sem '-'; se σ = '+', o complemento começa com '-'. | Após c_varre_σx ler um delimitador. | σ = '-': letra x → c_dispara_-x; outro símbolo → c_varre_-x. σ = '+': '-' → c_mira2_x; letra → c_varre_+x. |
| `c_mira2_x` | Sub-rotina | Lê a letra depois do '-' e compara com x. | Após c_mira_+x ler '-'. | Letra x → c_volta1_x. Outra letra → c_varre_+x. |
| `c_volta1_x` | Sub-rotina | Volta uma célula, do '-' para o delimitador. | Complemento '-x' encontrado. | '-' → c_dispara_+x. |
| `c_dispara_σx` | Sub-rotina | Marca o delimitador como disparado: a propagação 'f' é escrita se ainda neutra ('e' e 'f' ficam como estão). | Complemento encontrado, cabeça sobre o delimitador. | Escreve o delimitador disparado e segue → c_varre_σx. |
| `c_volta_fim` | Sub-rotina | Fim da varredura; volta ao marcador. | c_varre_σx leu o branco. | '#P' → p_busca_disparada. '#Q' → f3_confere. |
| `f3_busca_condenada` | 3 Conferência | Procura a próxima ocorrência condenada (delimitador com teste 'd'). | Após p_inicia_fase3 ou f3_baixa. | Condenada → c_le. Branco → q_aceita. |
| `f3_confere` | 3 Conferência | Varre a fita após a sub-rotina, apagando disparos de ocorrências não condenadas; um disparo numa ocorrência condenada significa que ℓ e ¬ℓ são ambos condenados. | Retorno da sub-rotina com marcador '#Q'. | Delimitador condenado e disparado → q_rejeita. Branco → f3_volta. |
| `f3_volta` | 3 Conferência | Volta ao marcador. | Fim da conferência sem contradição. | Ao ler '#Q' → f3_baixa. |
| `f3_baixa` | 3 Conferência | Troca a condenada já conferida (a primeira 'd') por 'n'. | Após voltar ao marcador. | → f3_busca_condenada. |
| `q_aceita` | Parada | Estado de aceitação (único elemento de F). Não tem transições. | f3_busca_condenada leu o branco: nenhuma contradição. | A máquina para e aceita. |
| `q_rejeita` | Parada | Estado de rejeição. Não pertence a F e não tem transições. | Entrada malformada (fase 1) ou ℓ e ¬ℓ condenados (fase 3). | A máquina para e rejeita. |
<!-- /GERADO:estados -->

### 2.2 Alfabeto da fita ($\Gamma$)

<!-- GERADO:gamma -->
| Símbolo | ∈ Σ? | Significado |
|---|---|---|
| `(` | sim | início de cláusula (antes do 1º literal); ocorrência não testada; propagação neutra |
| `(f` | não | início de cláusula (antes do 1º literal); ocorrência não testada; propagação disparada |
| `(e` | não | início de cláusula (antes do 1º literal); ocorrência não testada; propagação disparada e expandida |
| `(n` | não | início de cláusula (antes do 1º literal); ocorrência testada, não condenada; propagação neutra |
| `(nf` | não | início de cláusula (antes do 1º literal); ocorrência testada, não condenada; propagação disparada |
| `(ne` | não | início de cláusula (antes do 1º literal); ocorrência testada, não condenada; propagação disparada e expandida |
| `(d` | não | início de cláusula (antes do 1º literal); ocorrência condenada; propagação neutra |
| `(df` | não | início de cláusula (antes do 1º literal); ocorrência condenada; propagação disparada |
| `(de` | não | início de cláusula (antes do 1º literal); ocorrência condenada; propagação disparada e expandida |
| `\|` | sim | separador (antes do 2º literal); ocorrência não testada; propagação neutra |
| `\|f` | não | separador (antes do 2º literal); ocorrência não testada; propagação disparada |
| `\|e` | não | separador (antes do 2º literal); ocorrência não testada; propagação disparada e expandida |
| `\|n` | não | separador (antes do 2º literal); ocorrência testada, não condenada; propagação neutra |
| `\|nf` | não | separador (antes do 2º literal); ocorrência testada, não condenada; propagação disparada |
| `\|ne` | não | separador (antes do 2º literal); ocorrência testada, não condenada; propagação disparada e expandida |
| `\|d` | não | separador (antes do 2º literal); ocorrência condenada; propagação neutra |
| `\|df` | não | separador (antes do 2º literal); ocorrência condenada; propagação disparada |
| `\|de` | não | separador (antes do 2º literal); ocorrência condenada; propagação disparada e expandida |
| `)` | sim | fim de cláusula |
| `-` | sim | negação: o literal seguinte é ¬x |
| `a` … `z` | sim | variável (letra a–z) |
| `#P` | não | marcador do início da fita durante a fase 2 |
| `#Q` | não | marcador do início da fita durante a fase 3 |
| `_` | não | branco B (fora de Σ) |
<!-- /GERADO:gamma -->

### 2.3 Função de transição ($\delta$)

A tabela abaixo é a forma **compacta** de $\delta$: cada linha vale para todos os símbolos da classe
indicada. "Mantém" significa escrever o mesmo símbolo lido. "Demais símbolos" são os símbolos
**internos** (todo $\Gamma$ menos os marcadores e o branco) que não aparecem em outra linha do mesmo
estado, pois os invariantes de cada fase garantem que só esses ocorrem ali (Seção 4). As linhas dos
estados com `σx` ou `x` valem para todas as letras e, quando for o caso, para os dois sinais.

Cada linha da tabela expande-se em uma transição por símbolo da classe. A expansão completa, com
as 9.199 transições, está em [`delta_l2sat_completa.csv`](delta_l2sat_completa.csv).

<!-- GERADO:regras -->
| Estado atual | Símbolo lido | Símbolo escrito | Mov. | Próximo estado |
|---|---|---|---|---|
| `q0` | `(` | mantém | R | `v1` |
| `v1` | `-` | mantém | R | `v2` |
| `v1` | letra a–z (26 símbolos) | mantém | R | `v3` |
| `v2` | letra a–z (26 símbolos) | mantém | R | `v3` |
| `v3` | `\|` | mantém | R | `v4` |
| `v4` | `-` | mantém | R | `v5` |
| `v4` | letra a–z (26 símbolos) | mantém | R | `v6` |
| `v5` | letra a–z (26 símbolos) | mantém | R | `v6` |
| `v6` | `)` | mantém | R | `v7` |
| `v7` | `(` | mantém | R | `v1` |
| `v7` | B (fim da entrada): `_` | mantém | L | `v_retorna` |
| `q0` | qualquer outro símbolo de Σ ∪ {B} (30 símbolos) | mantém | R | `q_rejeita` |
| `v1` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `_` | mantém | R | `q_rejeita` |
| `v2` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `-` `_` | mantém | R | `q_rejeita` |
| `v3` | qualquer outro símbolo de Σ ∪ {B} (30 símbolos) | mantém | R | `q_rejeita` |
| `v4` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `_` | mantém | R | `q_rejeita` |
| `v5` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `-` `_` | mantém | R | `q_rejeita` |
| `v6` | qualquer outro símbolo de Σ ∪ {B} (30 símbolos) | mantém | R | `q_rejeita` |
| `v7` | qualquer outro símbolo de Σ ∪ {B} (29 símbolos) | mantém | R | `q_rejeita` |
| `v_retorna` | Σ (30 símbolos) | mantém | L | `v_retorna` |
| `v_retorna` | B (antes da entrada): `_` | `#P` | R | `p_busca_teste` |
| `p_busca_teste` | delimitador não testado: `(` `\|` | mantém | R | `c_le` |
| `p_busca_teste` | B: `_` | mantém | L | `p_inicia_fase3` |
| `p_busca_teste` | demais símbolos (44 símbolos) | mantém | R | `p_busca_teste` |
| `p_inicia_fase3` | `#P` | `#Q` | R | `f3_busca_condenada` |
| `p_inicia_fase3` | demais símbolos (46 símbolos) | mantém | L | `p_inicia_fase3` |
| `c_le` | letra x | mantém | L | `c_carrega_+x` |
| `c_le` | '-' (literal negado): `-` | mantém | R | `c_le_neg` |
| `c_le_neg` | letra x | mantém | L | `c_carrega_-x` |
| `c_carrega_σx` | marcador: `#P` `#Q` | mantém | R | `c_varre_σx` |
| `c_carrega_σx` | demais símbolos | mantém | L | `c_carrega_σx` |
| `c_varre_σx` | delimitador (qualquer marca) | mantém | R | `c_mira_σx` |
| `c_varre_σx` | B: `_` | mantém | L | `c_volta_fim` |
| `c_varre_σx` | letra, '-' ou ')' | mantém | R | `c_varre_σx` |
| `c_mira_σx` | σ = '+': '-' | mantém | R | `c_mira2_x` |
| `c_mira_σx` | σ = '+': letra | mantém | R | `c_varre_+x` |
| `c_dispara_σx` | delimitador (qualquer marca) (18 símbolos) | propagação 'f' (se neutra) | R | `c_varre_σx` |
| `c_mira_σx` | σ = '-': letra x | mantém | L | `c_dispara_-x` |
| `c_mira_σx` | σ = '-': outra letra ou '-' | mantém | R | `c_varre_-x` |
| `c_mira2_x` | letra x | mantém | L | `c_volta1_x` |
| `c_mira2_x` | outra letra | mantém | R | `c_varre_+x` |
| `c_volta1_x` | `-` | mantém | L | `c_dispara_+x` |
| `c_volta_fim` | #P (retorno à fase 2): `#P` | mantém | R | `p_busca_disparada` |
| `c_volta_fim` | #Q (retorno à fase 3): `#Q` | mantém | R | `f3_confere` |
| `c_volta_fim` | demais símbolos (46 símbolos) | mantém | L | `c_volta_fim` |
| `p_busca_disparada` | '(' disparado ('f'): `(f` `(nf` `(df` | propagação 'e' | R | `p_vai_barra` |
| `p_busca_disparada` | '\|' disparado ('f'): `\|f` `\|nf` `\|df` | propagação 'e' | L | `p_parceira_esq` |
| `p_busca_disparada` | B (ponto fixo): `_` | mantém | L | `p_fim_volta` |
| `p_busca_disparada` | demais símbolos (40 símbolos) | mantém | R | `p_busca_disparada` |
| `p_vai_barra` | '\|' (qualquer marca) (9 símbolos) | mantém | R | `c_le` |
| `p_vai_barra` | letra ou '-' (27 símbolos) | mantém | R | `p_vai_barra` |
| `p_parceira_esq` | letra x | mantém | L | `p_esq_x` |
| `p_esq_x` | '-' (literal negado): `-` | mantém | L | `c_carrega_-x` |
| `p_esq_x` | '(' (literal positivo) (9 símbolos) | mantém | L | `c_carrega_+x` |
| `p_fim_volta` | `#P` | mantém | R | `p_fim_busca` |
| `p_fim_volta` | demais símbolos (46 símbolos) | mantém | L | `p_fim_volta` |
| `p_fim_busca` | partida disparada ('f' ou 'e'): `(f` `(e` `\|f` `\|e` | `(d` ou '\|d' (condenada) | R | `p_limpa_dir` |
| `p_fim_busca` | partida neutra: `(` `\|` | `(n` ou '\|n' (não condenada) | R | `p_limpa_dir` |
| `p_fim_busca` | demais símbolos (40 símbolos) | mantém | R | `p_fim_busca` |
| `p_limpa_dir` | delimitador disparado ou expandido (12 símbolos) | propagação neutra | R | `p_limpa_dir` |
| `p_limpa_dir` | `_` | mantém | L | `p_limpa_esq` |
| `p_limpa_dir` | demais símbolos (34 símbolos) | mantém | R | `p_limpa_dir` |
| `p_limpa_esq` | delimitador disparado ou expandido (12 símbolos) | propagação neutra | L | `p_limpa_esq` |
| `p_limpa_esq` | `#P` | mantém | R | `p_busca_teste` |
| `p_limpa_esq` | demais símbolos (34 símbolos) | mantém | L | `p_limpa_esq` |
| `f3_busca_condenada` | delimitador condenado: `(d` `\|d` | mantém | R | `c_le` |
| `f3_busca_condenada` | B (nenhuma contradição): `_` | mantém | R | `q_aceita` |
| `f3_busca_condenada` | demais símbolos (44 símbolos) | mantém | R | `f3_busca_condenada` |
| `f3_confere` | delimitador condenado e disparado (ℓ e ¬ℓ condenados): `(df` `\|df` | mantém | R | `q_rejeita` |
| `f3_confere` | delimitador não condenado e disparado: `(f` `(nf` `\|f` `\|nf` | propagação neutra | R | `f3_confere` |
| `f3_confere` | B: `_` | mantém | L | `f3_volta` |
| `f3_confere` | demais símbolos (40 símbolos) | mantém | R | `f3_confere` |
| `f3_volta` | `#Q` | mantém | R | `f3_baixa` |
| `f3_volta` | demais símbolos (46 símbolos) | mantém | L | `f3_volta` |
| `f3_baixa` | '(d' ou '\|d': `(d` `\|d` | `(n` ou '\|n' | R | `f3_busca_condenada` |
| `f3_baixa` | demais símbolos (44 símbolos) | mantém | R | `f3_baixa` |
<!-- /GERADO:regras -->

---

## 3. Aceitação, rejeição e casos especiais

### 3.1 Condições de aceitação
$M$ aceita somente pela transição $\delta(\texttt{f3\_busca\_condenada}, B) = (\texttt{q\_aceita}, B, R)$,
isto é, quando a fase 3 termina sem encontrar par $\ell$, $\neg \ell$ de ocorrências condenadas.

### 3.2 Condições de rejeição
1. **Entrada malformada (fase 1).** Para cada estado de validação $v \in \{q_0, v_1, \dots, v_7\}$
   e cada símbolo $X \in \Sigma \cup \{B\}$ sem transição sintaticamente válida, define-se
   $\delta(v, X) = (\texttt{q\_rejeita}, X, R)$. A fase 1 é, portanto, **total** sobre
   $\Sigma \cup \{B\}$: toda palavra malformada é rejeitada explicitamente, sem depender de
   transições indefinidas.
2. **Contradição (fase 3).** $\delta(\texttt{f3\_confere}, X) = (\texttt{q\_rejeita}, X, R)$ para
   $X \in \{\texttt{(df}, \texttt{|df}\}$: a ocorrência é condenada e foi disparada a partir de outra
   condenada de literal complementar.

### 3.3 Tratamento de entradas malformadas

| Situação | Exemplo | Estado em que é detectada |
|---|---|---|
| Palavra vazia | $\varepsilon$ | `q0` lê B |
| Não começa com `(` | `a\|-b)` | `q0` |
| Cláusula vazia ou sem 1º literal | `()`, `(\|a)` | `v1` |
| Negação sem variável | `(-\|a)` | `v2` ou `v5` |
| Negação duplicada | `(--a\|b)` | `v2` |
| Variável com duas letras | `(ab\|c)` | `v3` lê `b` |
| Apenas um literal | `(a)` | `v3` lê `)` |
| Três ou mais literais | `(a\|-b\|c)` | `v6` lê a barra |
| Cláusula não fechada | `(a\|-b` | `v6` lê B |
| `)` excedente | `(a\|-b))` | `v7` |
| Cláusula iniciada e não concluída | `(a\|-b)(` | `v1` lê B |

### 3.4 Símbolos fora de $\Sigma$
Pela definição, entradas são palavras de $\Sigma^*$. Se a implementação receber uma palavra com
símbolo fora de $\Sigma$ (como `2`, `&` ou uma letra maiúscula), a fase 1 não tem transição para esse símbolo; a máquina
para num estado que não pertence a $F$, o que, pela convenção adotada, é rejeição. A implementação
(Etapa 4) informa esse caso como "parada sem transição definida".

### 3.5 Configurações sem transição definida nas fases 2 e 3
Para entradas bem formadas, os invariantes da Seção 4 garantem que a máquina nunca chega a uma
configuração sem transição fora de `q_aceita` e `q_rejeita`. Isso foi confirmado nos testes desta
etapa (Seção 7): nenhuma das 5.422 execuções terminou por transição indefinida fora da fase 1. Se isso
ocorresse, a execução seria uma rejeição pela convenção formal, mas a implementação a sinalizaria
como anomalia, pois indicaria um erro de projeto.

### 3.6 Limite de passos
$M$ é um decisor: para em toda entrada (Seção 5). O limite de passos da implementação é apenas uma
proteção. Uma execução que atinge o limite é registrada como **interrompida**, nem aceita nem
rejeitada, e é contabilizada à parte nos experimentos.

---

## 4. Invariantes que garantem a correção da construção

| Momento | Invariante |
|---|---|
| Em toda a execução | as letras, o `-` e o `)` nunca são alterados; só delimitadores e o branco à esquerda mudam |
| Fora da sub-rotina (fase 3) | nenhum delimitador tem marca de propagação (`f`, `e`) |
| Entrada na sub-rotina (`c_le`) | a cabeça está na primeira célula de um literal, logo à direita de um delimitador |
| Após `c_carrega_σx` | o estado guarda o literal de origem $(\sigma, x)$ e a cabeça está no marcador |
| Durante `c_varre_σx` | à esquerda da cabeça, toda ocorrência do literal complementar de $(\sigma, x)$ está disparada (ou já estava disparada ou expandida) |
| Após `c_volta_fim` | todas as ocorrências de $\neg\,\mathrm{lit}(\text{origem})$ estão disparadas; a cabeça está no marcador |
| Durante a fase 2 | delimitadores à esquerda da partida atual têm `n` ou `d`; à direita, o teste está vazio; a partida é o primeiro delimitador com teste vazio |
| Ao término de uma partida | a partida recebeu `d` se e somente se $\ell \rightsquigarrow \neg \ell$ (Lema 4 da Etapa 2); toda propagação foi apagada |
| Durante a fase 3 | todas as ocorrências têm `n` ou `d`; as condenadas à esquerda da atual já foram conferidas e rebaixadas a `n` |

A correspondência com a descrição de alto nível da Etapa 2 é direta:

| Passo da Etapa 2 (Seção 7.6) | Estados de $M$ |
|---|---|
| 1. Validar $w$ | `q0`, `v1`–`v7`, `v_retorna` |
| 2. Para cada ocorrência $o_s$ | `p_busca_teste`, `c_le`, `c_le_neg` |
| 2.1 Disparar as ocorrências de $\neg \ell$ | sub-rotina `c_*` |
| 2.2 Expandir disparadas até o ponto fixo | `p_busca_disparada`, `p_vai_barra`, `p_parceira_esq`, `p_esq_x`, `c_le`, sub-rotina |
| 2.3 Rotular a partida como condenada | `p_fim_volta`, `p_fim_busca` |
| 2.4 Apagar as marcas | `p_limpa_dir`, `p_limpa_esq` |
| 3. Procurar par condenado complementar | `p_inicia_fase3`, `f3_*`, sub-rotina |
| 4. Aceitar | `q_aceita` |

---

## 5. Parada e complexidade da máquina concreta

**Parada.** A fase 1 lê cada símbolo uma vez e volta ao início. Em cada partida, toda ocorrência é
expandida no máximo uma vez, pois a marca `e` nunca é removida dentro da partida. Há $2m$ partidas,
e cada uma termina com a gravação definitiva de `n` ou `d`. Na fase 3, cada condenada é conferida
uma vez e rebaixada a `n`. Toda varredura termina num marcador ou no branco. Logo, $M$ para em toda
entrada.

**Espaço.** A máquina só escreve na entrada e na célula à sua esquerda (o marcador), e só lê além
dela o branco à direita. O espaço usado é de $N + 2$ células, ou seja, $O(N)$.

**Tempo.** Seja $N = |w|$ e $m$ o número de cláusulas, com $5m \le N \le 7m$. Chamando de
**varredura** um percurso de cerca de $N$ células:

| Componente | Custo |
|---|---|
| Fase 1 | exatamente $2N + 2$ passos (entrada bem formada) |
| Uma chamada da sub-rotina | cerca de 3 varreduras (levar a origem ao marcador, varrer, voltar), mais até 4 passos por ocorrência disparada |
| Uma expansão | uma busca da próxima disparada e a ida até a parceira (cerca de 2 varreduras) e uma chamada da sub-rotina |
| Encerramento de uma partida | cerca de 6 varreduras (buscar a partida, ponto fixo, voltar, gravar e limpar as marcas nos dois sentidos) |
| Conferência de uma condenada (fase 3) | uma chamada da sub-rotina e cerca de 4 varreduras |

Se $E_s$ é o número de expansões da partida $s$ ($0 \le E_s \le 2m$), contando varreduras completas
o tempo total é, no máximo,

$$T(w) \;\lesssim\; \sum_{s=1}^{2m} \big[\,9 + 5\,E_s\,\big] N \;+\; \sum_{\text{condenadas}} 7N \;+\; O(m\,N),$$

e na prática é menor, porque parte das varreduras é parcial (a cabeça não percorre sempre a fita
inteira). O ajuste da Etapa 6 estima cerca de 7,2 varreduras por partida, 3,0 por expansão e 4,6 por
conferência.

- **Pior caso** ($E_s = 2m$ em toda partida): $T = O(m^2 N) = O(N^3)$. O limite é atingido: num anel de
  4 variáveis com cláusulas repetidas, medido no simulador, $T(N)/N^3$ fica em torno de $0{,}18$ para
  $N$ de 120 a 960.
- **Melhor caso** ($E_s = 0$): $T = \Theta(m N) = \Theta(N^2)$, pois $m = \Theta(N)$.

Portanto, $\Omega(N^2) \le T(N) \le O(N^3)$. Onde cada instância cai nessa faixa depende do tamanho
dos conjuntos alcançados em cada partida, isto é, da estrutura de implicações da fórmula. A análise
empírica (Etapa 6) vai medir esse comportamento.

---

## 6. Diagramas de estados

### 6.1 Visão por fases

```mermaid
flowchart LR
  A["Fase 1: validação<br/>q0 … v7"] -->|malformada| REJ(["q_rejeita"])
  A -->|"bem formada<br/>(escreve #P)"| B["p_busca_teste"]
  B -->|ocorrência não testada| S["Sub-rotina c_*<br/>lê a origem e dispara o complemento"]
  S -->|"marcador #P"| D["p_busca_disparada"]
  D -->|"disparada: parceira vira origem"| S
  D -->|ponto fixo| E["grava n/d<br/>e limpa as marcas"]
  E --> B
  B -->|"todas testadas<br/>(#P vira #Q)"| G["f3_busca_condenada"]
  G -->|"condenada vira origem"| S
  S -->|"marcador #Q"| H["f3_confere"]
  H -->|"ℓ e ¬ℓ condenados"| REJ
  H -->|sem contradição| G
  G -->|nenhuma condenada restante| ACE(["q_aceita"])
```

### 6.2 Diagrama completo (gerado de $\delta$)

Cada nó é uma **família** de estados: `σx` e `x` agrupam os estados que diferem apenas pelo sinal e
pela letra guardados no controle finito. Uma aresta $q \rightarrow p$ indica que existe ao menos um
símbolo $X$ com $\delta(q', X) = (p', \cdot, \cdot)$ para algum $q'$ de $q$ e algum $p'$ de $p$. Laços
$q \rightarrow q$ foram omitidos para legibilidade. Os rótulos completos estão na tabela da Seção 2.3.

<!-- GERADO:diagrama -->
```mermaid
flowchart LR
  subgraph F0["1 Validação"]
    q0["q0"]
    v1["v1"]
    v2["v2"]
    v3["v3"]
    v4["v4"]
    v5["v5"]
    v6["v6"]
    v7["v7"]
    v_retorna["v_retorna"]
  end
  subgraph F1["2 Propagação"]
    p_busca_teste["p_busca_teste"]
    p_busca_disparada["p_busca_disparada"]
    p_vai_barra["p_vai_barra"]
    p_parceira_esq["p_parceira_esq"]
    p_esq_x["p_esq_x"]
    p_fim_volta["p_fim_volta"]
    p_fim_busca["p_fim_busca"]
    p_limpa_dir["p_limpa_dir"]
    p_limpa_esq["p_limpa_esq"]
    p_inicia_fase3["p_inicia_fase3"]
  end
  subgraph F2["Sub-rotina"]
    c_le["c_le"]
    c_le_neg["c_le_neg"]
    c_carrega_Sx["c_carrega_σx"]
    c_varre_Sx["c_varre_σx"]
    c_mira_Sx["c_mira_σx"]
    c_mira2_x["c_mira2_x"]
    c_volta1_x["c_volta1_x"]
    c_dispara_Sx["c_dispara_σx"]
    c_volta_fim["c_volta_fim"]
  end
  subgraph F3["3 Conferência"]
    f3_busca_condenada["f3_busca_condenada"]
    f3_confere["f3_confere"]
    f3_volta["f3_volta"]
    f3_baixa["f3_baixa"]
  end
  subgraph F4["Parada"]
    q_aceita["q_aceita"]
    q_rejeita["q_rejeita"]
  end
  c_carrega_Sx --> c_varre_Sx
  c_dispara_Sx --> c_varre_Sx
  c_le --> c_carrega_Sx
  c_le --> c_le_neg
  c_le_neg --> c_carrega_Sx
  c_mira2_x --> c_varre_Sx
  c_mira2_x --> c_volta1_x
  c_mira_Sx --> c_dispara_Sx
  c_mira_Sx --> c_mira2_x
  c_mira_Sx --> c_varre_Sx
  c_varre_Sx --> c_mira_Sx
  c_varre_Sx --> c_volta_fim
  c_volta1_x --> c_dispara_Sx
  c_volta_fim --> f3_confere
  c_volta_fim --> p_busca_disparada
  f3_baixa --> f3_busca_condenada
  f3_busca_condenada --> c_le
  f3_busca_condenada --> q_aceita
  f3_confere --> f3_volta
  f3_confere --> q_rejeita
  f3_volta --> f3_baixa
  p_busca_disparada --> p_fim_volta
  p_busca_disparada --> p_parceira_esq
  p_busca_disparada --> p_vai_barra
  p_busca_teste --> c_le
  p_busca_teste --> p_inicia_fase3
  p_esq_x --> c_carrega_Sx
  p_fim_busca --> p_limpa_dir
  p_fim_volta --> p_fim_busca
  p_inicia_fase3 --> f3_busca_condenada
  p_limpa_dir --> p_limpa_esq
  p_limpa_esq --> p_busca_teste
  p_parceira_esq --> p_esq_x
  p_vai_barra --> c_le
  q0 --> q_rejeita
  q0 --> v1
  v1 --> q_rejeita
  v1 --> v2
  v1 --> v3
  v2 --> q_rejeita
  v2 --> v3
  v3 --> q_rejeita
  v3 --> v4
  v4 --> q_rejeita
  v4 --> v5
  v4 --> v6
  v5 --> q_rejeita
  v5 --> v6
  v6 --> q_rejeita
  v6 --> v7
  v7 --> q_rejeita
  v7 --> v1
  v7 --> v_retorna
  v_retorna --> p_busca_teste
```
<!-- /GERADO:diagrama -->

---

## 7. Verificação realizada nesta etapa

Antes de passar à implementação, a 7-upla foi testada com um laço mínimo de execução, descartável
e sem relação com o simulador oficial da Etapa 4:

| Verificação | Resultado |
|---|---|
| Estrutura: Σ ⊂ Γ, B ∈ Γ \ Σ, todos os estados usados, escritas em Γ, movimentos em {L, R}, `q_aceita` e `q_rejeita` sem transições, fase 1 total | OK |
| 8 exemplos da Etapa 2 e 14 palavras malformadas (inclusive com símbolos fora de Σ) | todos corretos |
| 3.000 fórmulas bem formadas (1 a 8 variáveis, 2 a 12 cláusulas, as cinco famílias do gerador), comparadas com força bruta | 1.668 aceitas e 1.332 rejeitadas, todas corretas |
| 2.000 palavras sobre `( ) \| - a b c`: metade aleatória, metade obtida por troca, remoção ou inserção de um símbolo numa fórmula válida | todas corretas; nenhuma parada por transição indefinida |
| 200 instâncias maiores (6 a 10 variáveis, 14 a 22 cláusulas), comparadas com força bruta | todas corretas |
| 200 instâncias com 14 a 26 variáveis (as 26 letras aparecem), comparadas com a referência por componentes fortemente conexas | todas corretas |
| Cobertura de δ | todos os 313 estados exercitados; 7.896 de 9.199 transições exercitadas |

As 1.303 transições não exercitadas são, na maioria, transições de passagem, definidas para uma classe
inteira de símbolos: combinações de uma letra de origem com letras que não aparecem junto dela nas
fórmulas testadas (por exemplo, a varredura `c_varre_σx` lendo cada uma das 26 letras para cada letra de
origem) ou combinações que os invariantes da Seção 4 excluem. As famílias com mais transições sem uso
são `c_varre_σx` (686), `c_carrega_σx` (202), `c_dispara_σx` (123), `p_esq_x` (87), `q0` (23). Elas foram mantidas porque restringir
cada classe ao mínimo deixaria a tabela mais difícil de ler sem ganho de correção. A validação
definitiva, com o simulador oficial e o algoritmo de referência, é feita na Etapa 5.

---

## 8. Simplificações adotadas

1. **Todas as ocorrências são testadas como partida**, mesmo quando um literal se repete. Isso
   simplifica a máquina; o custo extra está contabilizado na Seção 5.
2. **Sem parada antecipada.** A propagação vai até o ponto fixo, mesmo quando a partida já foi
   disparada.
3. **Símbolos de Γ com mais de um caractere.** Na implementação, símbolos como `(df` ou `#P` são
   cadeias Python, mas cada um ocupa **uma única célula** e é um único elemento de $\Gamma$. Os
   símbolos de $\Sigma$ têm um caractere cada, de modo que a entrada é dividida em símbolos
   caractere a caractere.
4. **Transições de passagem definidas por classe** (Seção 7), o que inclui algumas combinações
   inalcançáveis. Por serem inalcançáveis, elas não alteram o comportamento da máquina.

As otimizações dos itens 1 e 2 serão discutidas como trabalhos futuros, pois alterariam o custo
medido e exigiriam nova demonstração de correção.
