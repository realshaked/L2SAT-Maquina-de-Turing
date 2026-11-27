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
>    $w$ for malformada, **rejeite**. Caso contrário, volte ao início e escreve o marcador `#P` na
>    célula em branco imediatamente à esquerda da entrada.
> 2. **Propagação.** Enquanto houver ocorrência de literal não testada, tome a primeira delas,
>    $o_s$, com literal $\ell$:
>    1. marque $o_s$ como **origem** e execute a sub-rotina, que **dispara** todas as ocorrências de
>       $\neg \ell$;
>    2. enquanto houver ocorrência disparada e não expandida $o$: marque-a como expandida, marque
>       sua parceira $p(o)$ como origem e execute a sub-rotina, que dispara todas as ocorrências de
>       $\neg\,\mathrm{lit}(p(o))$;
>    3. se $o_s$ estiver disparada, grave nela **condenada**; senão, **testada**;
>    4. apague todas as marcas de disparo e expansão.
> 3. **Conferência.** Troque `#P` por `#Q`. Para cada ocorrência condenada $o$: marque-a como
>    origem e execute a sub-rotina, que dispara as ocorrências de $\neg\,\mathrm{lit}(o)$; se alguma
>    ocorrência disparada também for condenada, **rejeite**; senão, apague os disparos e grave $o$
>    como testada.
> 4. **Aceite**."

**Sub-rotina "dispara o complemento da origem".** Com exatamente uma ocorrência marcada como
origem, de sinal $\sigma$ e nome $u$:

1. marca como **candidatas** todas as ocorrências de sinal oposto a $\sigma$;
2. para cada bit $\beta$ de $u$, da esquerda para a direita: marca $\beta$ como comparado, guarda-o no
   estado e varre a fita; em cada candidata, compara $\beta$ com o primeiro bit ainda não comparado
   dela, marcando-o se for igual e descartando a candidata se for diferente ou se o nome dela tiver
   acabado;
3. descarta as candidatas cujo nome ainda tem bits não comparados (nome mais longo que $u$);
4. numa última varredura para a esquerda, torna **disparadas** as candidatas restantes (exatamente
   as ocorrências com nome $u$ e sinal oposto), retira o papel de origem e desmarca os bits;
5. ao chegar ao marcador, retorna à fase 2 se ele for `#P` e à fase 3 se for `#Q`.

O marcador funciona, ao mesmo tempo, como **delimitador esquerdo** da fita e como **endereço de
retorno** da sub-rotina. Isso evita duplicar os 19 estados da sub-rotina para cada ponto de chamada.

### 1.1 Organização da fita

A cláusula $(x_1 \lor \neg x_2)$, codificada `(+1|-10)`, ocupa 8 células:

| Célula | `(` | `+` | `1` | `\|` | `-` | `1` | `0` | `)` |
|---|---|---|---|---|---|---|---|---|
| Papel | delimitador do 1º literal | sinal do 1º literal | nome | delimitador do 2º literal | sinal do 2º literal | nome | nome | fim |
| Marcas guardadas | situação do teste (`n`, `d`) | propagação (`f`, `e`) e papel (`s`, `c`) | comparado (`*`) | situação do teste | propagação e papel | comparado | comparado | — |

Assim, cada ocorrência de literal tem **duas** células de controle: o delimitador que a precede
guarda a situação permanente do teste, e o sinal guarda as marcas temporárias. Cada combinação de
símbolo original e marcas é um símbolo distinto de $\Gamma$ (técnica de múltiplas trilhas). Por
exemplo, `-fc` é um sinal negativo, disparado, que é candidato na comparação em curso.

### 1.2 Exemplo de execução

Instantâneos reais da fita, extraídos da execução de $M$ (a fita está no início de cada fase):

```
entrada (+1|+1)(-1|-1)           ≡ (x1 ∨ x1) ∧ (¬x1 ∨ ¬x1)          — insatisfatível
passo    30  p_busca_teste      #P ( + 1 | + 1 ) ( - 1 | - 1 )       fim da fase 1
passo   601  p_fim_volta        #P ( +e 1 | +e 1 ) ( -e 1 | -e 1 )   ponto fixo da 1ª partida
passo   648  p_busca_teste      #P (d + 1 | + 1 ) ( - 1 | - 1 )      1ª ocorrência condenada
passo  2542  p_busca_teste      #P (d + 1 |d + 1 ) (d - 1 |d - 1 )   todas condenadas
passo  2672  f3_confere         #Q (d + 1 |d + 1 ) (d -f 1 |d -f 1 ) ¬x1 disparada a partir de x1
passo  2681  q_rejeita                                                ¬x1 também condenada: rejeita

entrada (+1|-10)(+10|+1)         ≡ (x1 ∨ ¬x2) ∧ (x2 ∨ x1)            — satisfatível
passo    34  p_busca_teste      #P ( + 1 | - 1 0 ) ( + 1 0 | + 1 )
passo   545  p_fim_volta        #P (n + 1 | - 1 0 ) ( +e 1 0 | + 1 ) partida -10 alcança +10 e para
passo  1168  p_busca_teste      #P (n + 1 |n - 1 0 ) (n + 1 0 |n + 1 ) nenhuma condenada
passo  1219  q_aceita
```

---

## 2. A 7-upla $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$

<!-- GERADO:resumo -->
**|Q| = 51 estados, |Σ| = 7, |Γ| = 32, |δ| = 734 transições, 128 regras compactas.** Verificação estrutural: OK.
<!-- /GERADO:resumo -->

| Componente | Definição |
|---|---|
| $Q$ | 51 estados, descritos na Seção 2.1 |
| $\Sigma$ | `(` `)` `\|` `+` `-` `0` `1` (7 símbolos) |
| $\Gamma$ | $\Sigma$ ∪ {versões marcadas} ∪ {`#P`, `#Q`} ∪ {B}, com 32 símbolos (Seção 2.2) |
| $\delta$ | função parcial $Q \times \Gamma \rightharpoonup Q \times \Gamma \times \{L, R\}$ (Seção 2.3) |
| $q_0$ | `q0` |
| $B$ | `_` (sublinhado), o símbolo branco; $B \in \Gamma \setminus \Sigma$ |
| $F$ | {`q_aceita`} |

O estado `q_rejeita` pertence a $Q \setminus F$ e não tem transições. Parar nele, ou em qualquer
configuração sem transição definida, significa rejeitar (convenção de Hopcroft, Motwani e Ullman).

### 2.1 Estados ($Q$)

Os estados com sufixo $\sigma \in \{+, -\}$ ou $\beta \in \{0, 1\}$ representam dois estados cada,
um para cada valor guardado no controle finito (técnica de armazenamento no estado). Por exemplo,
`c_leva_β` corresponde a `c_leva_0` e `c_leva_1`. Com isso, as 41 linhas da tabela correspondem
aos 51 estados de $Q$.

<!-- GERADO:estados -->
| Estado | Fase | Finalidade | Quando é acessado | Quando sai (transição) |
|---|---|---|---|---|
| `q0` | 1 Validação | Estado inicial; espera o '(' da primeira cláusula. | Início da computação, cabeça na primeira célula da entrada. | '(' → v1. Qualquer outro símbolo, ou branco (entrada vazia) → q_rejeita. |
| `v1` | 1 Validação | Espera o sinal do 1º literal. | Após ler '('. | '+' ou '-' → v2. Outro → q_rejeita. |
| `v2` | 1 Validação | Espera o 1º bit do nome do 1º literal. | Após o sinal. | '0' ou '1' → v3. Outro (nome vazio) → q_rejeita. |
| `v3` | 1 Validação | Lê o restante do nome do 1º literal. | Após o 1º bit. | Bit → v3. '\|' → v4. Outro → q_rejeita. |
| `v4` | 1 Validação | Espera o sinal do 2º literal. | Após '\|'. | '+' ou '-' → v5. Outro → q_rejeita. |
| `v5` | 1 Validação | Espera o 1º bit do nome do 2º literal. | Após o sinal. | '0' ou '1' → v6. Outro → q_rejeita. |
| `v6` | 1 Validação | Lê o restante do nome do 2º literal. | Após o 1º bit. | Bit → v6. ')' → v7. Outro → q_rejeita. |
| `v7` | 1 Validação | Cláusula completa (estado final do autômato de validação). | Após ')'. | '(' → v1. Branco → v_retorna (entrada bem formada). Outro → q_rejeita. |
| `v_retorna` | 1 Validação | Volta ao início e escreve o marcador '#P' no branco à esquerda da entrada. | Entrada bem formada (v7 leu o branco final). | Ao ler o branco à esquerda: escreve '#P' → p_busca_teste. |
| `p_busca_teste` | 2 Propagação | Procura a próxima ocorrência não testada (delimitador '(' ou '\|' sem marca). | Após escrever '#P' ou após limpar as marcas de uma partida. | Delimitador não testado → p_marca_partida. Branco → p_inicia_fase3. |
| `p_marca_partida` | 2 Propagação | Marca a ocorrência de partida como origem e chama a sub-rotina. | Sobre o sinal da ocorrência de partida. | Escreve o papel 's' → c_volta_σ. |
| `p_busca_disparada` | 2 Propagação | Procura ocorrência disparada e ainda não expandida (propagação 'f'). | Retorno da sub-rotina com marcador '#P'. | Encontrou → marca 'e' (expandida) → p_qual_literal. Branco → p_fim_volta (ponto fixo). |
| `p_qual_literal` | 2 Propagação | Lê o delimitador à esquerda para saber se a expandida é o 1º ou o 2º literal. | Logo após marcar uma ocorrência como expandida. | '(' → p_vai_barra (parceira à direita). '\|' → p_parceira_esq (parceira à esquerda). |
| `p_vai_barra` | 2 Propagação | Anda para a direita até a '\|' da cláusula. | A expandida é o 1º literal. | Ao ler '\|' → p_parceira_dir. |
| `p_parceira_dir` | 2 Propagação | Marca o sinal do 2º literal (parceira) como origem. | Logo após a '\|'. | Escreve o papel 's' → c_volta_σ. |
| `p_parceira_esq` | 2 Propagação | Anda à esquerda sobre o nome do 1º literal e o marca como origem. | A expandida é o 2º literal. | Ao ler o sinal: escreve o papel 's' → c_volta_σ. |
| `p_fim_volta` | 2 Propagação | Ponto fixo atingido; volta ao marcador. | p_busca_disparada leu o branco. | Ao ler '#P' → p_fim_busca. |
| `p_fim_busca` | 2 Propagação | Procura a ocorrência de partida (primeiro delimitador não testado). | Após voltar ao marcador. | Delimitador não testado → p_fim_le. |
| `p_fim_le` | 2 Propagação | Lê a propagação da ocorrência de partida: disparada significa ℓ ⇝ ¬ℓ. | Sobre o sinal da partida. | Disparada ('f' ou 'e') → p_condena. Neutra → p_nao_condena. |
| `p_condena` | 2 Propagação | Grava 'd' (condenada) no delimitador da partida. | Partida disparada. | → p_limpa_dir. |
| `p_nao_condena` | 2 Propagação | Grava 'n' (testada, não condenada) no delimitador da partida. | Partida não disparada. | → p_limpa_dir. |
| `p_limpa_dir` | 2 Propagação | Apaga as marcas de propagação à direita. | Após gravar o resultado da partida. | Ao ler o branco → p_limpa_esq. |
| `p_limpa_esq` | 2 Propagação | Apaga as marcas de propagação à esquerda. | Após p_limpa_dir. | Ao ler '#P' → p_busca_teste. |
| `p_inicia_fase3` | 2 Propagação | Todas as ocorrências foram testadas; troca '#P' por '#Q'. | p_busca_teste leu o branco. | Ao ler '#P': escreve '#Q' → f3_busca_condenada. |
| `c_volta_σ` | Sub-rotina | Leva o sinal σ da origem até o marcador (σ ∈ {+, -}). | Após marcar uma origem (p_marca_partida, p_parceira_*, f3_marca_origem). | Ao ler o marcador → c_candidatas_σ. |
| `c_candidatas_σ` | Sub-rotina | Varre a fita marcando como candidatas ('c') as ocorrências de sinal oposto a σ. | Logo após o marcador. | Ao ler o branco → c_busca_origem. |
| `c_busca_origem` | Sub-rotina | Anda à esquerda até o sinal da origem. | Após marcar candidatas ou após uma varredura de comparação. | Ao ler a origem → c_bit_origem. |
| `c_bit_origem` | Sub-rotina | Procura o próximo bit ainda não comparado do nome da origem. | Logo à direita do sinal da origem. | Bit β: marca-o → c_leva_β. Fim do nome → c_fim_origem. |
| `c_leva_β` | Sub-rotina | Leva o bit β (guardado no estado) até o marcador. | Após marcar um bit da origem. | Ao ler o marcador → c_varre_β. |
| `c_varre_β` | Sub-rotina | Varre a fita procurando candidatas. | Após c_leva_β, c_compara_β ou c_descarta_β. | Candidata → c_compara_β. Branco → c_busca_origem. |
| `c_compara_β` | Sub-rotina | Compara o 1º bit não comparado da candidata com β. | Logo à direita do sinal de uma candidata. | Igual: marca → c_varre_β. Diferente ou nome esgotado → c_descarta_β. |
| `c_descarta_β` | Sub-rotina | Volta ao sinal da candidata e retira seu papel de candidata. | Candidata com nome diferente. | Ao ler o sinal → c_varre_β. |
| `c_fim_origem` | Sub-rotina | O nome da origem acabou; volta ao marcador. | c_bit_origem leu um delimitador. | Ao ler o marcador → c_varre_final. |
| `c_varre_final` | Sub-rotina | Varre a fita conferindo as candidatas restantes. | Após c_fim_origem. | Candidata → c_confere_final. Branco → c_aplica. |
| `c_confere_final` | Sub-rotina | Verifica se a candidata ainda tem bit não comparado (nome mais longo). | Logo à direita do sinal de uma candidata. | Bit não comparado → c_descarta_final. Delimitador → c_varre_final (sobrevivente). |
| `c_descarta_final` | Sub-rotina | Retira o papel de candidata de nome mais longo que o da origem. | Após c_confere_final. | Ao ler o sinal → c_varre_final. |
| `c_aplica` | Sub-rotina | Varre à esquerda: candidatas sobreviventes viram disparadas, a origem perde o papel e os bits são desmarcados. | Após c_varre_final. | '#P' → p_busca_disparada. '#Q' → f3_confere. |
| `f3_busca_condenada` | 3 Conferência | Procura a próxima ocorrência condenada ('(d' ou '\|d'). | Após p_inicia_fase3 ou f3_baixa. | Condenada → f3_marca_origem. Branco → q_aceita. |
| `f3_marca_origem` | 3 Conferência | Marca a condenada como origem e chama a sub-rotina. | Sobre o sinal da condenada. | Escreve o papel 's' → c_volta_σ. |
| `f3_confere` | 3 Conferência | Varre a fita após a sub-rotina, apagando disparos de ocorrências não condenadas. | Retorno da sub-rotina com marcador '#Q'. | Delimitador condenado → f3_confere_d. Branco → f3_volta. |
| `f3_confere_d` | 3 Conferência | A ocorrência atual é condenada: se estiver disparada, ℓ e ¬ℓ são ambos condenados. | Após um delimitador condenado. | Sinal disparado → q_rejeita. Delimitador não condenado → f3_confere. Branco → f3_volta. |
| `f3_volta` | 3 Conferência | Volta ao marcador. | Fim da conferência sem contradição. | Ao ler '#Q' → f3_baixa. |
| `f3_baixa` | 3 Conferência | Troca a condenada já conferida (a primeira 'd') por 'n'. | Após voltar ao marcador. | → f3_busca_condenada. |
| `q_aceita` | Parada | Estado de aceitação (único elemento de F). Não tem transições. | f3_busca_condenada leu o branco: nenhuma contradição. | A máquina para e aceita. |
| `q_rejeita` | Parada | Estado de rejeição. Não pertence a F e não tem transições. | Entrada malformada (fase 1) ou ℓ e ¬ℓ condenados (fase 3). | A máquina para e rejeita. |
<!-- /GERADO:estados -->

### 2.2 Alfabeto da fita ($\Gamma$)

<!-- GERADO:gamma -->
| Símbolo | ∈ Σ? | Significado |
|---|---|---|
| `(` | sim | início de cláusula (antes do 1º literal); ocorrência não testada |
| `(n` | não | início de cláusula (antes do 1º literal); ocorrência testada, não condenada |
| `(d` | não | início de cláusula (antes do 1º literal); ocorrência condenada |
| `\|` | sim | separador (antes do 2º literal); ocorrência não testada |
| `\|n` | não | separador (antes do 2º literal); ocorrência testada, não condenada |
| `\|d` | não | separador (antes do 2º literal); ocorrência condenada |
| `)` | sim | fim de cláusula |
| `+` | sim | sinal positivo; propagação neutra; papel neutro |
| `+s` | não | sinal positivo; propagação neutra; papel origem |
| `+c` | não | sinal positivo; propagação neutra; papel candidata |
| `+f` | não | sinal positivo; propagação disparada; papel neutro |
| `+fs` | não | sinal positivo; propagação disparada; papel origem |
| `+fc` | não | sinal positivo; propagação disparada; papel candidata |
| `+e` | não | sinal positivo; propagação disparada e expandida; papel neutro |
| `+es` | não | sinal positivo; propagação disparada e expandida; papel origem |
| `+ec` | não | sinal positivo; propagação disparada e expandida; papel candidata |
| `-` | sim | sinal negativo; propagação neutra; papel neutro |
| `-s` | não | sinal negativo; propagação neutra; papel origem |
| `-c` | não | sinal negativo; propagação neutra; papel candidata |
| `-f` | não | sinal negativo; propagação disparada; papel neutro |
| `-fs` | não | sinal negativo; propagação disparada; papel origem |
| `-fc` | não | sinal negativo; propagação disparada; papel candidata |
| `-e` | não | sinal negativo; propagação disparada e expandida; papel neutro |
| `-es` | não | sinal negativo; propagação disparada e expandida; papel origem |
| `-ec` | não | sinal negativo; propagação disparada e expandida; papel candidata |
| `0` | sim | bit 0 do nome |
| `1` | sim | bit 1 do nome |
| `0*` | não | bit 0 do nome (já comparado) |
| `1*` | não | bit 1 do nome (já comparado) |
| `#P` | não | marcador do início da fita durante a fase 2 |
| `#Q` | não | marcador do início da fita durante a fase 3 |
| `_` | não | branco B (fora de Σ) |
<!-- /GERADO:gamma -->

### 2.3 Função de transição ($\delta$)

A tabela abaixo é a forma **compacta** de $\delta$: cada linha vale para todos os símbolos da classe
indicada. "Mantém" significa escrever o mesmo símbolo lido. "Demais símbolos" são os símbolos da
classe de passagem do estado (indicada entre parênteses) que não aparecem em outra linha do mesmo
estado. Para os estados da sub-rotina, a classe de passagem é todo o $\Gamma$ menos marcadores e
branco; para os demais estados, é o conjunto dos símbolos sem papel de origem ou candidata e sem
bits marcados, pois os invariantes de cada fase garantem que só esses ocorrem ali (Seção 4).

Cada linha da tabela expande-se em uma transição por símbolo da classe. A expansão completa, com
as 734 transições, está em [`delta_l2sat_completa.csv`](delta_l2sat_completa.csv).

<!-- GERADO:regras -->
| Estado atual | Símbolo lido | Símbolo escrito | Mov. | Próximo estado |
|---|---|---|---|---|
| `q0` | `(` | mantém | R | `v1` |
| `v1` | `+` `-` | mantém | R | `v2` |
| `v2` | `0` `1` | mantém | R | `v3` |
| `v3` | `0` `1` | mantém | R | `v3` |
| `v3` | `\|` | mantém | R | `v4` |
| `v4` | `+` `-` | mantém | R | `v5` |
| `v5` | `0` `1` | mantém | R | `v6` |
| `v6` | `0` `1` | mantém | R | `v6` |
| `v6` | `)` | mantém | R | `v7` |
| `v7` | `(` | mantém | R | `v1` |
| `v7` | B (fim da entrada): `_` | mantém | L | `v_retorna` |
| `q0` | qualquer outro símbolo de Σ ∪ {B} (7 símbolos) | mantém | R | `q_rejeita` |
| `v1` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `0` `1` `_` | mantém | R | `q_rejeita` |
| `v2` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `+` `-` `_` | mantém | R | `q_rejeita` |
| `v3` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `+` `-` `_` | mantém | R | `q_rejeita` |
| `v4` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `0` `1` `_` | mantém | R | `q_rejeita` |
| `v5` | qualquer outro símbolo de Σ ∪ {B}: `(` `)` `\|` `+` `-` `_` | mantém | R | `q_rejeita` |
| `v6` | qualquer outro símbolo de Σ ∪ {B}: `(` `\|` `+` `-` `_` | mantém | R | `q_rejeita` |
| `v7` | qualquer outro símbolo de Σ ∪ {B}: `)` `\|` `+` `-` `0` `1` | mantém | R | `q_rejeita` |
| `v_retorna` | Σ (7 símbolos) | mantém | L | `v_retorna` |
| `v_retorna` | B (antes da entrada): `_` | `#P` | R | `p_busca_teste` |
| `p_busca_teste` | delimitador não testado: `(` `\|` | mantém | R | `p_marca_partida` |
| `p_busca_teste` | B: `_` | mantém | L | `p_inicia_fase3` |
| `p_busca_teste` | demais símbolos (13 símbolos) | mantém | R | `p_busca_teste` |
| `p_marca_partida` | `+` | `+s` (origem) | L | `c_volta_+` |
| `p_marca_partida` | `-` | `-s` (origem) | L | `c_volta_-` |
| `p_inicia_fase3` | `#P` | `#Q` | R | `f3_busca_condenada` |
| `p_inicia_fase3` | demais símbolos (15 símbolos) | mantém | L | `p_inicia_fase3` |
| `c_volta_+` | marcador: `#P` `#Q` | mantém | R | `c_candidatas_+` |
| `c_volta_+` | demais símbolos (29 símbolos) | mantém | L | `c_volta_+` |
| `c_candidatas_+` | sinal '-' com papel neutro: `-` `-f` `-e` | papel 'c' (candidata) | R | `c_candidatas_+` |
| `c_candidatas_+` | B: `_` | mantém | L | `c_busca_origem` |
| `c_candidatas_+` | demais símbolos (26 símbolos) | mantém | R | `c_candidatas_+` |
| `c_volta_-` | marcador: `#P` `#Q` | mantém | R | `c_candidatas_-` |
| `c_volta_-` | demais símbolos (29 símbolos) | mantém | L | `c_volta_-` |
| `c_candidatas_-` | sinal '+' com papel neutro: `+` `+f` `+e` | papel 'c' (candidata) | R | `c_candidatas_-` |
| `c_candidatas_-` | B: `_` | mantém | L | `c_busca_origem` |
| `c_candidatas_-` | demais símbolos (26 símbolos) | mantém | R | `c_candidatas_-` |
| `c_busca_origem` | sinal com papel 's': `+s` `+fs` `+es` `-s` `-fs` `-es` | mantém | R | `c_bit_origem` |
| `c_busca_origem` | demais símbolos (23 símbolos) | mantém | L | `c_busca_origem` |
| `c_bit_origem` | bit já comparado: `0*` `1*` | mantém | R | `c_bit_origem` |
| `c_bit_origem` | `0` | `0*` | L | `c_leva_0` |
| `c_bit_origem` | `1` | `1*` | L | `c_leva_1` |
| `c_bit_origem` | '\|' ou ')' (fim do nome): `\|` `\|n` `\|d` `)` | mantém | L | `c_fim_origem` |
| `c_leva_0` | marcador: `#P` `#Q` | mantém | R | `c_varre_0` |
| `c_leva_0` | demais símbolos (29 símbolos) | mantém | L | `c_leva_0` |
| `c_varre_0` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | mantém | R | `c_compara_0` |
| `c_varre_0` | B: `_` | mantém | L | `c_busca_origem` |
| `c_varre_0` | demais símbolos (23 símbolos) | mantém | R | `c_varre_0` |
| `c_compara_0` | bit já comparado: `0*` `1*` | mantém | R | `c_compara_0` |
| `c_compara_0` | '0' (igual): `0` | `0*` | R | `c_varre_0` |
| `c_compara_0` | '1' (diferente): `1` | mantém | L | `c_descarta_0` |
| `c_compara_0` | '\|' ou ')' (nome da candidata acabou): `\|` `\|n` `\|d` `)` | mantém | L | `c_descarta_0` |
| `c_descarta_0` | bit: `0` `1` `0*` `1*` | mantém | L | `c_descarta_0` |
| `c_descarta_0` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | papel neutro | R | `c_varre_0` |
| `c_leva_1` | marcador: `#P` `#Q` | mantém | R | `c_varre_1` |
| `c_leva_1` | demais símbolos (29 símbolos) | mantém | L | `c_leva_1` |
| `c_varre_1` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | mantém | R | `c_compara_1` |
| `c_varre_1` | B: `_` | mantém | L | `c_busca_origem` |
| `c_varre_1` | demais símbolos (23 símbolos) | mantém | R | `c_varre_1` |
| `c_compara_1` | bit já comparado: `0*` `1*` | mantém | R | `c_compara_1` |
| `c_compara_1` | '1' (igual): `1` | `1*` | R | `c_varre_1` |
| `c_compara_1` | '0' (diferente): `0` | mantém | L | `c_descarta_1` |
| `c_compara_1` | '\|' ou ')' (nome da candidata acabou): `\|` `\|n` `\|d` `)` | mantém | L | `c_descarta_1` |
| `c_descarta_1` | bit: `0` `1` `0*` `1*` | mantém | L | `c_descarta_1` |
| `c_descarta_1` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | papel neutro | R | `c_varre_1` |
| `c_fim_origem` | marcador: `#P` `#Q` | mantém | R | `c_varre_final` |
| `c_fim_origem` | demais símbolos (29 símbolos) | mantém | L | `c_fim_origem` |
| `c_varre_final` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | mantém | R | `c_confere_final` |
| `c_varre_final` | B: `_` | mantém | L | `c_aplica` |
| `c_varre_final` | demais símbolos (23 símbolos) | mantém | R | `c_varre_final` |
| `c_confere_final` | bit já comparado: `0*` `1*` | mantém | R | `c_confere_final` |
| `c_confere_final` | bit não comparado (nome mais longo): `0` `1` | mantém | L | `c_descarta_final` |
| `c_confere_final` | '\|' ou ')' (nomes idênticos): `\|` `\|n` `\|d` `)` | mantém | R | `c_varre_final` |
| `c_descarta_final` | bit: `0` `1` `0*` `1*` | mantém | L | `c_descarta_final` |
| `c_descarta_final` | sinal candidata: `+c` `+fc` `+ec` `-c` `-fc` `-ec` | papel neutro | R | `c_varre_final` |
| `c_aplica` | sinal candidata (sobrevivente): `+c` `+fc` `+ec` `-c` `-fc` `-ec` | disparada ('f' se neutra), papel neutro | L | `c_aplica` |
| `c_aplica` | sinal origem: `+s` `+fs` `+es` `-s` `-fs` `-es` | papel neutro | L | `c_aplica` |
| `c_aplica` | bit marcado: `0*` `1*` | desmarca | L | `c_aplica` |
| `c_aplica` | #P (retorno à fase 2): `#P` | mantém | R | `p_busca_disparada` |
| `c_aplica` | #Q (retorno à fase 3): `#Q` | mantém | R | `f3_confere` |
| `c_aplica` | demais símbolos (15 símbolos) | mantém | L | `c_aplica` |
| `p_busca_disparada` | sinal disparado ('f'): `+f` `-f` | propagação 'e' | L | `p_qual_literal` |
| `p_busca_disparada` | B (ponto fixo): `_` | mantém | L | `p_fim_volta` |
| `p_busca_disparada` | demais símbolos (13 símbolos) | mantém | R | `p_busca_disparada` |
| `p_qual_literal` | '(' (1º literal): `(` `(n` `(d` | mantém | R | `p_vai_barra` |
| `p_qual_literal` | '\|' (2º literal): `\|` `\|n` `\|d` | mantém | L | `p_parceira_esq` |
| `p_vai_barra` | `\|` `\|n` `\|d` | mantém | R | `p_parceira_dir` |
| `p_vai_barra` | sinal ou bit (8 símbolos) | mantém | R | `p_vai_barra` |
| `p_parceira_dir` | sinal '+': `+` `+f` `+e` | papel 's' (origem) | L | `c_volta_+` |
| `p_parceira_esq` | sinal '+': `+` `+f` `+e` | papel 's' (origem) | L | `c_volta_+` |
| `p_parceira_dir` | sinal '-': `-` `-f` `-e` | papel 's' (origem) | L | `c_volta_-` |
| `p_parceira_esq` | sinal '-': `-` `-f` `-e` | papel 's' (origem) | L | `c_volta_-` |
| `p_parceira_esq` | bit: `0` `1` | mantém | L | `p_parceira_esq` |
| `p_fim_volta` | `#P` | mantém | R | `p_fim_busca` |
| `p_fim_volta` | demais símbolos (15 símbolos) | mantém | L | `p_fim_volta` |
| `p_fim_busca` | delimitador não testado: `(` `\|` | mantém | R | `p_fim_le` |
| `p_fim_busca` | demais símbolos (13 símbolos) | mantém | R | `p_fim_busca` |
| `p_fim_le` | sinal disparado ('f' ou 'e'): `+f` `+e` `-f` `-e` | mantém | L | `p_condena` |
| `p_fim_le` | sinal neutro: `+` `-` | mantém | L | `p_nao_condena` |
| `p_condena` | `(` | `(d` | R | `p_limpa_dir` |
| `p_condena` | `\|` | `\|d` | R | `p_limpa_dir` |
| `p_nao_condena` | `(` | `(n` | R | `p_limpa_dir` |
| `p_nao_condena` | `\|` | `\|n` | R | `p_limpa_dir` |
| `p_limpa_dir` | sinal disparado ou expandido: `+f` `+e` `-f` `-e` | propagação neutra | R | `p_limpa_dir` |
| `p_limpa_dir` | `_` | mantém | L | `p_limpa_esq` |
| `p_limpa_dir` | demais símbolos (11 símbolos) | mantém | R | `p_limpa_dir` |
| `p_limpa_esq` | sinal disparado ou expandido: `+f` `+e` `-f` `-e` | propagação neutra | L | `p_limpa_esq` |
| `p_limpa_esq` | `#P` | mantém | R | `p_busca_teste` |
| `p_limpa_esq` | demais símbolos (11 símbolos) | mantém | L | `p_limpa_esq` |
| `f3_busca_condenada` | delimitador condenado: `(d` `\|d` | mantém | R | `f3_marca_origem` |
| `f3_busca_condenada` | B (nenhuma contradição): `_` | mantém | R | `q_aceita` |
| `f3_busca_condenada` | demais símbolos (13 símbolos) | mantém | R | `f3_busca_condenada` |
| `f3_marca_origem` | `+` | `+s` (origem) | L | `c_volta_+` |
| `f3_marca_origem` | `-` | `-s` (origem) | L | `c_volta_-` |
| `f3_confere` | delimitador condenado: `(d` `\|d` | mantém | R | `f3_confere_d` |
| `f3_confere` | sinal disparado: `+f` `-f` | propagação neutra | R | `f3_confere` |
| `f3_confere` | B: `_` | mantém | L | `f3_volta` |
| `f3_confere` | demais símbolos (11 símbolos) | mantém | R | `f3_confere` |
| `f3_confere_d` | sinal disparado (ℓ e ¬ℓ condenados): `+f` `-f` | mantém | R | `q_rejeita` |
| `f3_confere_d` | delimitador não condenado ou ')': `(` `(n` `\|` `\|n` `)` | mantém | R | `f3_confere` |
| `f3_confere_d` | B: `_` | mantém | L | `f3_volta` |
| `f3_confere_d` | demais símbolos (8 símbolos) | mantém | R | `f3_confere_d` |
| `f3_volta` | `#Q` | mantém | R | `f3_baixa` |
| `f3_volta` | demais símbolos (15 símbolos) | mantém | L | `f3_volta` |
| `f3_baixa` | `(d` | `(n` | R | `f3_busca_condenada` |
| `f3_baixa` | `\|d` | `\|n` | R | `f3_busca_condenada` |
| `f3_baixa` | demais símbolos (13 símbolos) | mantém | R | `f3_baixa` |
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
2. **Contradição (fase 3).** $\delta(\texttt{f3\_confere\_d}, X) = (\texttt{q\_rejeita}, X, R)$ para todo
   sinal $X$ disparado: a ocorrência atual é condenada e foi disparada a partir de outra condenada
   de literal complementar.

### 3.3 Tratamento de entradas malformadas

| Situação | Exemplo | Estado em que é detectada |
|---|---|---|
| Palavra vazia | $\varepsilon$ | `q0` lê B |
| Não começa com `(` | `+1\|-10)` | `q0` |
| Cláusula vazia ou sem sinal | `()`, `(1\|-10)` | `v1` |
| Nome vazio | `(+\|-1)` | `v2` ou `v5` |
| Sinal duplicado | `(--1\|+1)` | `v2` |
| Apenas um literal | `(+1)` | `v3` lê `)` |
| Três ou mais literais | `(+1\|-10\|+11)` | `v6` lê a barra |
| Cláusula não fechada | `(+1\|-10` | `v6` lê B |
| `)` excedente | `(+1\|-10))` | `v7` |
| Cláusula iniciada e não concluída | `(+1\|-10)(` | `v1` lê B |

### 3.4 Símbolos fora de $\Sigma$
Pela definição, entradas são palavras de $\Sigma^*$. Se a implementação receber uma palavra com
símbolo fora de $\Sigma$ (como `2` ou `&`), a fase 1 não tem transição para esse símbolo; a máquina
para num estado que não pertence a $F$, o que, pela convenção adotada, é rejeição. A implementação
(Etapa 4) informa esse caso como "parada sem transição definida".

### 3.5 Configurações sem transição definida nas fases 2 e 3
Para entradas bem formadas, os invariantes da Seção 4 garantem que a máquina nunca chega a uma
configuração sem transição fora de `q_aceita` e `q_rejeita`. Isso foi confirmado nos testes desta
etapa (Seção 7): nenhuma das mais de 10.000 execuções terminou por transição indefinida. Se isso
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
| Fora da sub-rotina (fases 2 e 3) | nenhum sinal tem papel `s` ou `c`; nenhum bit está marcado |
| Entrada na sub-rotina | exatamente um sinal tem papel `s` (a origem); nenhum tem papel `c` |
| Após `c_candidatas_σ` | têm papel `c` exatamente as ocorrências de sinal oposto a $\sigma$ |
| Após processar $j$ bits da origem | as candidatas restantes são as de sinal oposto cujos $j$ primeiros bits coincidem com os da origem, e esses $j$ bits estão marcados nelas |
| Após `c_varre_final` | as candidatas restantes são exatamente as ocorrências de $\neg\,\mathrm{lit}(\text{origem})$ |
| Após `c_aplica` | essas ocorrências estão disparadas (ou já estavam disparadas ou expandidas); vale de novo o invariante "fora da sub-rotina" |
| Durante a fase 2 | delimitadores à esquerda da partida atual têm `n` ou `d`; à direita, nenhuma marca; a partida é o primeiro delimitador sem marca |
| Ao término de uma partida | a partida recebeu `d` se e somente se $\ell \rightsquigarrow \neg \ell$ (Lema 4 da Etapa 2); toda propagação foi apagada |
| Durante a fase 3 | todas as ocorrências têm `n` ou `d`; as condenadas à esquerda da atual já foram conferidas e rebaixadas a `n` |

A correspondência com a descrição de alto nível da Etapa 2 é direta:

| Passo da Etapa 2 (Seção 7.6) | Estados de $M$ |
|---|---|
| 1. Validar $w$ | `q0`, `v1`–`v7`, `v_retorna` |
| 2. Para cada ocorrência $o_s$ | `p_busca_teste`, `p_marca_partida` |
| 2.1 Disparar as ocorrências de $\neg \ell$ | sub-rotina `c_*` |
| 2.2 Expandir disparadas até o ponto fixo | `p_busca_disparada`, `p_qual_literal`, `p_vai_barra`, `p_parceira_dir`, `p_parceira_esq`, sub-rotina |
| 2.3 Rotular a partida como condenada | `p_fim_volta`, `p_fim_busca`, `p_fim_le`, `p_condena`, `p_nao_condena` |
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
dela o branco à direita. O espaço usado é de $N + 3$ células, ou seja, $O(N)$.

**Tempo.** Seja $N = |w|$, $m$ o número de cláusulas e $k$ o comprimento dos nomes (largura fixa,
como nas instâncias geradas). Chamando de **varredura** um percurso de cerca de $N$ células:

| Componente | Custo |
|---|---|
| Fase 1 | exatamente $2N + 2$ passos (entrada bem formada) |
| Uma chamada da sub-rotina (nome da origem com $k$ bits) | cerca de $3k + 6$ varreduras, mais desvios de $O(k)$ por candidata descartada |
| Uma expansão | uma busca parcial (até 1 varredura) e uma chamada da sub-rotina |
| Encerramento de uma partida | cerca de 4 varreduras |
| Conferência de uma condenada (fase 3) | uma chamada da sub-rotina e cerca de 3 varreduras |

Se $E_s$ é o número de expansões da partida $s$ ($0 \le E_s \le 2m$), o tempo total é

$$T(w) \approx \sum_{s=1}^{2m} \big[(1 + E_s)(3k + 6) + E_s + 5\big] N \;+\; O(m\,k\,N).$$

- **Pior caso** ($E_s = 2m$ em toda partida): $T = O(m^2 k N)$. Como $m(2k + 5) = N$, isso dá
  $T = O(m N^2) = O(N^3 / k) \subseteq O(N^3)$.
- **Melhor caso** ($E_s = 0$): $T = \Theta(m k N) = \Theta(N^2)$, pois $m k \approx N/2$.

Portanto, para as famílias de largura fixa, $\Omega(N^2) \le T(N) \le O(N^3)$. Onde cada instância
cai nessa faixa depende do tamanho dos conjuntos alcançados em cada partida, isto é, da estrutura
de implicações da fórmula. A análise empírica (Etapa 6) vai medir esse comportamento.

---

## 6. Diagramas de estados

### 6.1 Visão por fases

```mermaid
flowchart LR
  A["Fase 1: validação<br/>q0 … v7"] -->|malformada| REJ(["q_rejeita"])
  A -->|"bem formada<br/>(escreve #P)"| B["p_busca_teste"]
  B -->|ocorrência não testada| C["p_marca_partida"]
  C --> S["Sub-rotina c_*<br/>dispara o complemento da origem"]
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

Uma aresta $q \rightarrow p$ indica que existe ao menos um símbolo $X$ com
$\delta(q, X) = (p, \cdot, \cdot)$. Laços $q \rightarrow q$ foram omitidos para legibilidade. Os
rótulos completos estão na tabela da Seção 2.3.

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
    p_marca_partida["p_marca_partida"]
    p_busca_disparada["p_busca_disparada"]
    p_qual_literal["p_qual_literal"]
    p_vai_barra["p_vai_barra"]
    p_parceira_dir["p_parceira_dir"]
    p_parceira_esq["p_parceira_esq"]
    p_fim_volta["p_fim_volta"]
    p_fim_busca["p_fim_busca"]
    p_fim_le["p_fim_le"]
    p_condena["p_condena"]
    p_nao_condena["p_nao_condena"]
    p_limpa_dir["p_limpa_dir"]
    p_limpa_esq["p_limpa_esq"]
    p_inicia_fase3["p_inicia_fase3"]
  end
  subgraph F2["Sub-rotina"]
    c_volta_mais["c_volta_+"]
    c_volta_menos["c_volta_-"]
    c_candidatas_mais["c_candidatas_+"]
    c_candidatas_menos["c_candidatas_-"]
    c_busca_origem["c_busca_origem"]
    c_bit_origem["c_bit_origem"]
    c_leva_0["c_leva_0"]
    c_leva_1["c_leva_1"]
    c_varre_0["c_varre_0"]
    c_varre_1["c_varre_1"]
    c_compara_0["c_compara_0"]
    c_compara_1["c_compara_1"]
    c_descarta_0["c_descarta_0"]
    c_descarta_1["c_descarta_1"]
    c_fim_origem["c_fim_origem"]
    c_varre_final["c_varre_final"]
    c_confere_final["c_confere_final"]
    c_descarta_final["c_descarta_final"]
    c_aplica["c_aplica"]
  end
  subgraph F3["3 Conferência"]
    f3_busca_condenada["f3_busca_condenada"]
    f3_marca_origem["f3_marca_origem"]
    f3_confere["f3_confere"]
    f3_confere_d["f3_confere_d"]
    f3_volta["f3_volta"]
    f3_baixa["f3_baixa"]
  end
  subgraph F4["Parada"]
    q_aceita["q_aceita"]
    q_rejeita["q_rejeita"]
  end
  c_aplica --> f3_confere
  c_aplica --> p_busca_disparada
  c_bit_origem --> c_fim_origem
  c_bit_origem --> c_leva_0
  c_bit_origem --> c_leva_1
  c_busca_origem --> c_bit_origem
  c_candidatas_mais --> c_busca_origem
  c_candidatas_menos --> c_busca_origem
  c_compara_0 --> c_descarta_0
  c_compara_0 --> c_varre_0
  c_compara_1 --> c_descarta_1
  c_compara_1 --> c_varre_1
  c_confere_final --> c_descarta_final
  c_confere_final --> c_varre_final
  c_descarta_0 --> c_varre_0
  c_descarta_1 --> c_varre_1
  c_descarta_final --> c_varre_final
  c_fim_origem --> c_varre_final
  c_leva_0 --> c_varre_0
  c_leva_1 --> c_varre_1
  c_varre_0 --> c_busca_origem
  c_varre_0 --> c_compara_0
  c_varre_1 --> c_busca_origem
  c_varre_1 --> c_compara_1
  c_varre_final --> c_aplica
  c_varre_final --> c_confere_final
  c_volta_mais --> c_candidatas_mais
  c_volta_menos --> c_candidatas_menos
  f3_baixa --> f3_busca_condenada
  f3_busca_condenada --> f3_marca_origem
  f3_busca_condenada --> q_aceita
  f3_confere --> f3_confere_d
  f3_confere --> f3_volta
  f3_confere_d --> f3_confere
  f3_confere_d --> f3_volta
  f3_confere_d --> q_rejeita
  f3_marca_origem --> c_volta_mais
  f3_marca_origem --> c_volta_menos
  f3_volta --> f3_baixa
  p_busca_disparada --> p_fim_volta
  p_busca_disparada --> p_qual_literal
  p_busca_teste --> p_inicia_fase3
  p_busca_teste --> p_marca_partida
  p_condena --> p_limpa_dir
  p_fim_busca --> p_fim_le
  p_fim_le --> p_condena
  p_fim_le --> p_nao_condena
  p_fim_volta --> p_fim_busca
  p_inicia_fase3 --> f3_busca_condenada
  p_limpa_dir --> p_limpa_esq
  p_limpa_esq --> p_busca_teste
  p_marca_partida --> c_volta_mais
  p_marca_partida --> c_volta_menos
  p_nao_condena --> p_limpa_dir
  p_parceira_dir --> c_volta_mais
  p_parceira_dir --> c_volta_menos
  p_parceira_esq --> c_volta_mais
  p_parceira_esq --> c_volta_menos
  p_qual_literal --> p_parceira_esq
  p_qual_literal --> p_vai_barra
  p_vai_barra --> p_parceira_dir
  q0 --> q_rejeita
  q0 --> v1
  v1 --> q_rejeita
  v1 --> v2
  v2 --> q_rejeita
  v2 --> v3
  v3 --> q_rejeita
  v3 --> v4
  v4 --> q_rejeita
  v4 --> v5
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
| 8 exemplos da Etapa 2 e 11 palavras malformadas | todos corretos |
| 6.000 fórmulas aleatórias bem formadas (nomes de comprimentos variados, com prefixos comuns e zeros à esquerda), comparadas com força bruta | 4.795 aceitas e 1.205 rejeitadas, todas corretas |
| 4.000 palavras aleatórias sobre Σ e mutações de palavras válidas | todas corretas; nenhuma parada por transição indefinida |
| 400 instâncias maiores (até 10 variáveis e 22 cláusulas), comparadas com força bruta | todas corretas |
| Cobertura de δ | todos os 51 estados exercitados; 602 de 734 transições exercitadas |

As transições não exercitadas são, na maioria, transições de passagem, definidas para uma classe
inteira de símbolos, em combinações que os invariantes da Seção 4 excluem (por exemplo, sinais
candidatos em `c_volta_σ`, quando ainda não há candidatas). Elas foram mantidas porque restringir
cada classe ao mínimo deixaria a tabela mais difícil de ler sem ganho de correção. A validação
definitiva, com o simulador oficial e o algoritmo de referência, é feita na Etapa 5.

---

## 8. Simplificações adotadas

1. **Todas as ocorrências são testadas como partida**, mesmo quando um literal se repete. Isso
   simplifica a máquina; o custo extra está contabilizado na Seção 5.
2. **Sem parada antecipada.** A propagação vai até o ponto fixo, mesmo quando a partida já foi
   disparada.
3. **Símbolos de Γ com mais de um caractere.** Na implementação, símbolos como `-fc` ou `#P` são
   cadeias Python, mas cada um ocupa **uma única célula** e é um único elemento de $\Gamma$. Os
   símbolos de $\Sigma$ têm um caractere cada, de modo que a entrada é dividida em símbolos
   caractere a caractere.
4. **Transições de passagem definidas por classe** (Seção 7), o que inclui algumas combinações
   inalcançáveis. Por serem inalcançáveis, elas não alteram o comportamento da máquina.

As otimizações dos itens 1 e 2 serão discutidas como trabalhos futuros, pois alterariam o custo
medido e exigiriam nova demonstração de correção.
