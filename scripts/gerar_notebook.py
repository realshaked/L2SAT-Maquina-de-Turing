"""
Gera notebook/L2SAT_Maquina_de_Turing.ipynb, a versão de apresentação do trabalho.

O notebook é enxuto: textos curtos, um módulo de src/ por célula '%%writefile' (o código
mostrado é exatamente o código executado) e somente as tabelas e gráficos exigidos. O
material completo (demonstrações, relatórios de cada etapa) fica em docs/.

Uso (na raiz do projeto):
    python scripts/gerar_notebook.py          # gera o notebook sem saídas
    python scripts/executar_notebook.py       # executa-o do início ao fim e grava as saídas
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "notebook", "L2SAT_Maquina_de_Turing.ipynb")
sys.path.insert(0, os.path.join(RAIZ, "src"))

import delta_l2sat as d  # noqa: E402
import experimentos as ex  # noqa: E402


def dec(x: float, casas: int = 2) -> str:
    """Número com vírgula decimal (padrão brasileiro)."""
    return f"{x:.{casas}f}".replace(".", ",")


def mil(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def calcular_variaveis() -> dict:
    """
    Números citados nos textos do notebook. Os que vêm do experimento são calculados dos dados em
    resultados/, para que o texto nunca diverja deles (tokens @NOME@ nos textos).
    """
    with open(os.path.join(RAIZ, "tests", "test_maquina_turing.py"), encoding="utf-8") as f:
        n_testes = len(re.findall(r"^    def test_", f.read(), flags=re.M))
    v = {"Q": len(d.Q), "FAMILIAS": len(d.DESCRICAO_ESTADOS), "SIGMA": len(d.SIGMA), "GAMMA": len(d.GAMMA),
         "DELTA": mil(len(d.DELTA)), "REGRAS": len(d.REGRAS), "TESTES": n_testes}
    caminho = os.path.join(RAIZ, "resultados", "dados_experimentais.csv")
    if not os.path.exists(caminho):
        print("AVISO: resultados/dados_experimentais.csv não existe; números do experimento ficam como '?'.")
        return v
    import numpy as np
    try:
        df = ex.carregar_dados(caminho)
        ex.por_instancia(df)
        v.update(_numeros_do_experimento(df, np))
    except Exception as erro:       # dados antigos ou experimento ainda em andamento
        print(f"AVISO: números do experimento indisponíveis ({type(erro).__name__}: {erro}).")
    return v


def _numeros_do_experimento(df, np) -> dict:
    v = {}
    resumo = ex.resumo_por_tamanho(df)
    aj = ex.tabela_ajustes(resumo).set_index("serie")
    inst = ex.trabalho_por_instancia(ex.por_instancia(df))
    fit = ex.ajustar_modelo_custo(inst)
    v.update({
        "EXECS": mil(len(df)), "N_MIN": int(resumo["tamanho"].min()), "N_MAX": int(resumo["tamanho"].max()),
        "EXP_PRI": dec(aj.loc["principal", "expoente_b"]), "EXP_ALE": dec(aj.loc["aleatoria", "expoente_b"]),
        "EXP_PIOR": dec(aj.loc["pior_caso", "expoente_b"]),
        "IC_MIN": dec(aj["ic95_b_inf"].min()), "IC_MAX": dec(aj["ic95_b_sup"].max()),
        "ERRO_MIN": f"{100 * min(aj['mape_linear'].min(), aj['mape_exponencial'].min()):.0f}%",
        "ERRO_MAX": f"{100 * max(aj['mape_linear'].max(), aj['mape_exponencial'].max()):.0f}%",
        "R2": dec(fit["r2"], 5), "R2_V": dec(fit["r2"], 5).replace(",", "{,}"),
        "ALFA": dec(fit["alfa"], 1), "BETA": dec(fit["beta"], 1), "GAMA": dec(fit["gama"], 1),
        "ERRO_MED": dec(100 * fit["erro_relativo_mediano"], 1),
    })
    ale = inst[inst["serie"] == "aleatoria"]
    v["PCT_SAT_ALE"] = f"{100 * ale['satisfativel_ref'].mean():.0f}%"
    for serie, chave in (("principal", "RAZAO_PRI"), ("pior_caso", "RAZAO_PIOR")):
        g = inst[inst["serie"] == serie]
        g = g[g["tamanho"] == g["tamanho"].max()]
        v[chave] = dec(g[~g["satisfativel_ref"]]["passos"].mean() / g[g["satisfativel_ref"]]["passos"].mean(), 1)
    pior = resumo[(resumo["serie"] == "pior_caso") & (resumo["m"] >= 17)]
    v["EXP_FIM"] = dec(np.polyfit(np.log(pior["tamanho"]), np.log(pior["passos_media"]), 1)[0])
    v["MAX_PASSOS"] = dec(df["passos"].max() / 1e6, 1)
    ns = 1e9 * inst["tempo_mediana_s"] / inst["passos"]
    v["NS_PASSO"] = f"{ns[inst['passos'] >= 100_000].median():.0f}"
    amb = os.path.join(RAIZ, "resultados", "ambiente.json")
    if os.path.exists(amb):
        with open(amb, encoding="utf-8") as f:
            v["DURACAO"] = f"{json.load(f)['duracao_total_s'] / 60:.0f}"
    return v


VARS = calcular_variaveis()

# Integrantes do grupo (até 3): edite aqui e regenere o notebook.
INTEGRANTES = [
    ("Nome do integrante 1", "matrícula"),
    ("Nome do integrante 2", "matrícula"),
    ("Nome do integrante 3", "matrícula"),
]

# Usuário e repositório no GitHub (usados no selo do Colab e no endereço dos dados do experimento).
USUARIO_GITHUB = "realshaked"
REPOSITORIO = "L2SAT-Maquina-de-Turing"
URL_REPO = f"https://github.com/{USUARIO_GITHUB}/{REPOSITORIO}"
URL_COLAB = f"https://colab.research.google.com/github/{USUARIO_GITHUB}/{REPOSITORIO}/blob/main/notebook/L2SAT_Maquina_de_Turing.ipynb"
URL_DADOS = f"https://raw.githubusercontent.com/{USUARIO_GITHUB}/{REPOSITORIO}/main/resultados/dados_experimentais.csv"

celulas = []


def md(texto: str) -> None:
    for chave, valor in VARS.items():
        texto = texto.replace(f"@{chave}@", str(valor))
    celulas.append(("markdown", texto.strip("\n")))


def code(texto: str) -> None:
    celulas.append(("code", texto.strip("\n")))


def escrever_modulo(caminho_relativo: str, pasta_var: str, explicacao: str) -> None:
    """Um título recolhível, a explicação do módulo e uma célula %%writefile com o arquivo inteiro."""
    nome = os.path.basename(caminho_relativo)
    with open(os.path.join(RAIZ, caminho_relativo), encoding="utf-8") as f:
        conteudo = f.read().rstrip("\n")
    md(f"#### Código: `{nome}`\n\n{explicacao}")
    code(f"%%writefile {{{pasta_var}}}/{nome}\n{conteudo}")


# ================================================================ abertura
integrantes = "\n".join(f"- {nome} — {matricula}" for nome, matricula in INTEGRANTES)
md(rf"""
# Implementação e Análise de Máquinas de Turing — L2SAT

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)]({URL_COLAB})

**Linguagem:** L2SAT — fórmulas booleanas em forma normal conjuntiva com dois literais por cláusula
(2-FNC) que são satisfatíveis.

**Integrantes:**
{integrantes}

**Sumário:** 1. Introdução · 2. Definição formal · 3. Implementação · 4. Testes · 5. Análise de
complexidade · 6. Discussão · 7. Conclusão · 8. Referências

**Como executar:** *Ambiente de execução → Executar tudo* (menos de 5 minutos, sem instalar nada). As
células de código longas ficam sob títulos próprios, que podem ser recolhidos pela seta ao lado do
título. Demonstrações completas e relatórios de cada etapa: pasta `docs/` do
[repositório]({URL_REPO}).
""")

code(rf'''
# Configuração: pastas do projeto, caminho de importação e bibliotecas (todas já instaladas no Colab).
import os
import platform
import sys

import matplotlib
import numpy
import pandas as pd

RAIZ = os.path.abspath("..") if os.path.basename(os.getcwd()) == "notebook" else os.getcwd()
SRC = os.path.join(RAIZ, "src")                  # módulos gravados pelas células %%writefile
TESTES = os.path.join(RAIZ, "tests")             # testes automatizados
RESULTADOS = os.path.join(RAIZ, "resultados")    # dados do experimento
for pasta in (SRC, TESTES, RESULTADOS):
    os.makedirs(pasta, exist_ok=True)
if SRC not in sys.path:
    sys.path.insert(0, SRC)

URL_DADOS = "{URL_DADOS}"   # dados do experimento completo (seção 5)
pd.set_option("display.max_rows", 200)
pd.set_option("display.max_colwidth", 120)
print(f"Python {{platform.python_version()}} | numpy {{numpy.__version__}} | pandas {{pd.__version__}} | "
      f"matplotlib {{matplotlib.__version__}}")
''')

# ================================================================ 1. Introdução
md(r"""
# 1. INTRODUÇÃO

**Problema.** Dada uma fórmula booleana em forma normal conjuntiva com exatamente dois literais por
cláusula, decidir se alguma atribuição de valores às variáveis a torna verdadeira (2-SAT). Exemplo:
$(a \lor \neg b) \land (b \lor c)$ é satisfatível com $a = b = c = 1$.

**Linguagem escolhida.** $L_{2SAT} = \{\langle \varphi \rangle \mid \varphi \text{ é uma fórmula 2-FNC satisfatível}\}$.

**Motivação.**
- 2-SAT está em P (Aspvall, Plass & Tarjan, 1979), enquanto 3-SAT é NP-completo (Sipser, 2007): uma
  pequena mudança no tamanho das cláusulas muda a complexidade do problema.
- O algoritmo clássico é linear numa máquina RAM. Implementá-lo numa Máquina de Turing de fita única
  permite **medir** o custo de não ter acesso direto à memória.

**Objetivos.** Definir a codificação e a linguagem; projetar e implementar uma MT que decide
$L_{2SAT}$; validá-la com testes; medir o número de transições em função do tamanho da entrada e
compará-lo com a análise teórica.

**Máquinas de Turing.** Usamos $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ (Hopcroft, Motwani &
Ullman, 2006): estados, alfabeto de entrada, alfabeto da fita, função de transição parcial
$\delta: Q \times \Gamma \rightharpoonup Q \times \Gamma \times \{L, R\}$, estado inicial, branco e
estados de aceitação. A máquina para quando não há transição e aceita se parar num estado de $F$.
Ela **decide** $L$ se para em toda entrada e aceita exatamente as palavras de $L$.
""")

# ================================================================ 2. Definição formal
md(r"""
# 2. DEFINIÇÃO FORMAL DA MÁQUINA DE TURING

## 2.1 Problema e codificação da entrada

Uma **variável** vale 0 ou 1; um **literal** é $x$ ou $\neg x$; uma **cláusula** é $(a \lor b)$, com
exatamente dois literais (a cláusula unitária $(x)$ é escrita $(x \lor x)$); a **fórmula** é a
conjunção de $m \geq 1$ cláusulas.

**Alfabeto de entrada:** $\Sigma$ = { `(` `)` `|` `-` `a` … `z` }. Cada variável é uma letra minúscula
(`a` a `z`, no máximo 26 variáveis); o literal $x$ é escrito `x`, o literal $\neg x$ é escrito `-x` (a
negação é o prefixo `-`), a cláusula $(a \lor b)$ é escrita `(a|b)`, e a fórmula é a concatenação das
cláusulas.

- `(a|-b)(b|c)` ≡ $(a \lor \neg b) \land (b \lor c)$ — satisfatível
- `(a|a)(-a|-a)` ≡ $a \land \neg a$ — insatisfatível
- malformadas: `(a)` (um literal), `(a|-b|c)` (três), `(2|-a)` (símbolo fora de $\Sigma$),
  `(a|-b` (incompleta) e a palavra vazia ε

As palavras bem formadas formam uma linguagem regular, reconhecida por um autômato de 8 estados, que é
a fase 1 da máquina. Duas ocorrências são da mesma variável quando têm a mesma letra. Cada literal
negado custa um símbolo `-` a mais: com $m$ cláusulas e $t$ literais negados, $|w| = 5m + t$.

## 2.2 A linguagem L2SAT

$$L_{2SAT} = \{\, w \in \Sigma^* \mid w = \langle \varphi \rangle,\ \varphi \text{ é 2-FNC satisfatível} \,\}$$

Ficam **fora** da linguagem as palavras malformadas (inclusive ε) e as codificações de fórmulas
insatisfatíveis. Um decisor rejeita os dois casos e para em toda entrada.

## 2.3 Estratégia de solução

Cada cláusula $(a \lor b)$ equivale a duas implicações, $\neg a \to b$ e $\neg b \to a$. Elas formam o
**grafo de implicação**, cujos vértices são os literais.

> **Teorema (Aspvall, Plass & Tarjan, 1979).** $\varphi$ é insatisfatível se e somente se existe uma
> variável $x$ com $x \rightsquigarrow \neg x$ e $\neg x \rightsquigarrow x$, isto é, $x$ e $\neg x$
> na mesma componente fortemente conexa.

| Estratégia | Tempo (máquina RAM) | Numa MT de fita única |
|---|---|---|
| Força bruta | $O(2^n m)$ | exponencial |
| Resolução (Krom, 1967) | polinomial | precisa guardar muitas cláusulas novas |
| Retrocesso limitado (Even, Itai & Shamir, 1976) | $O(nm)$ | precisa gravar e desfazer atribuições |
| Componentes fortemente conexas (Tarjan; Kosaraju–Sharir) | $O(n + m)$ | pilha, recursão e vetores: inviável de simular |
| **Alcançabilidade por marcação (escolhida)** | polinomial | só varreduras e marcas na fita |

**A estratégia da MT** decide **o mesmo critério** do teorema, sem construir o grafo: cada cláusula
escrita na fita já é um par de arestas. Para cada ocorrência de literal $\ell$, a máquina propaga
marcas pela fórmula ("se $\neg a$ foi alcançado e existe $(a \lor b)$, então $b$ é alcançado") até um
ponto fixo. Se $\neg \ell$ for alcançado, a ocorrência é **condenada**. A fórmula é rejeitada se
houver condenadas de $\ell$ e de $\neg \ell$.

A correção se apoia em três fatos, demonstrados em `docs/etapa2_fundamentacao.md`:
1. o teorema acima;
2. se $x$ e $\neg x$ se alcançam, ambos aparecem na fórmula, então basta testar as ocorrências
   presentes;
3. as marcas representam exatamente o conjunto de literais alcançados.

## 2.4 Descrição de alto nível

> $M$ = "Com entrada $w$:
> 1. **Validação.** Se $w$ for malformada, rejeite. Escreva o marcador `#P` antes da entrada.
> 2. **Propagação.** Para cada ocorrência $\ell$: dispare as ocorrências de $\neg \ell$; expanda as
>    disparadas até o ponto fixo; se $\ell$ ficou disparada, grave `d` (condenada), senão `n`
>    (testada); apague as marcas temporárias.
> 3. **Conferência.** Troque `#P` por `#Q`. Se houver condenadas de $\ell$ e de $\neg \ell$, rejeite.
> 4. Aceite."

"Disparar todas as ocorrências de um literal" é uma **sub-rotina**: ela lê o literal de origem (o sinal e a
letra), guarda-o no estado, volta ao marcador e faz uma única varredura da fita, disparando as
ocorrências do literal complementar (mesma letra, sinal oposto). Como a MT não tem pilha de chamadas, o
marcador `#P`/`#Q` serve também de endereço de retorno da sub-rotina.

**As marcas ficam no delimitador** que antecede cada literal (`(` ou `|`), porque um literal positivo
é só uma letra e não tem célula de sinal. O delimitador guarda o resultado do teste (`n` ou `d`) e a
propagação (`f` disparada, `e` expandida); cada combinação é um símbolo de $\Gamma$. Por exemplo, `|df`
é o separador de uma ocorrência condenada e disparada. As letras, o `-` e o `)` nunca são alterados.

## 2.5 A 7-upla

| Componente | Valor |
|---|---|
| $Q$ | @Q@ estados, em @FAMILIAS@ famílias (tabela abaixo) |
| $\Sigma$ | os @SIGMA@ símbolos da codificação: `(`, `)`, `\|`, `-` e as letras `a` … `z` |
| $\Gamma$ | @GAMMA@ símbolos: $\Sigma$, os delimitadores marcados, os marcadores `#P` e `#Q` e o branco |
| $\delta$ | @DELTA@ transições, descritas por @REGRAS@ regras (tabela abaixo) |
| $q_0$ | `q0` |
| $B$ | `_` |
| $F$ | {`q_aceita`}; o estado `q_rejeita` não pertence a $F$ |

A 7-upla está escrita **como dados** no módulo abaixo, e as tabelas seguintes são geradas dessas
mesmas estruturas. Assim, a definição apresentada é exatamente a máquina executada.
""")

escrever_modulo("src/delta_l2sat.py", "SRC", r"""
- Σ, Γ e o branco; Q com a descrição de cada estado (fase, finalidade, quando é acessado e quando sai).
- δ construída por **regras**: cada regra vale para um estado e uma classe de símbolos. O construtor
  expande as regras em transições individuais e recusa duplicatas, o que garante o determinismo.
- Verificação estrutural da 7-upla e funções que geram as tabelas.
""")
md("Importamos a definição e conferimos sua estrutura.")
code(r'''
# Importa a 7-upla e confere suas propriedades (Σ ⊂ Γ, B ∉ Σ, estados de parada sem transições etc.).
import delta_l2sat as definicao

print(definicao.resumo())
print("Verificação estrutural:", definicao.verificar_estrutura() or "OK")
''')
md("### Estados ($Q$)\n\nCada estado com sua fase, finalidade, quando é acessado e quando sai. Estados "
   "com sufixo σx valem por 52 (2 sinais × 26 letras) e os com sufixo x valem por 26: o sinal e a letra do "
   "literal de origem ficam guardados no controle finito.")
code(r'''
# Tabela de estados, gerada da definição.
pd.DataFrame([(nome, *descricao) for nome, descricao in definicao.DESCRICAO_ESTADOS.items()],
             columns=["estado", "fase", "finalidade", "quando é acessado", "quando sai"])
''')
md("### Alfabeto da fita ($\\Gamma$)")
code(r'''
# Os símbolos de Γ e o significado de cada um (as 26 letras numa só linha).
linhas_gamma = []
for x in definicao.GAMMA:
    if x in definicao.LETRAS[1:]:
        continue
    rotulo = "a … z" if x == "a" else x
    linhas_gamma.append((rotulo, "sim" if x in definicao.SIGMA else "não", definicao.significado(x)))
pd.DataFrame(linhas_gamma, columns=["símbolo", "∈ Σ?", "significado"])
''')
md("### Função de transição ($\\delta$)\n\nCada linha é uma **regra**, que vale para todos os símbolos da "
   "classe indicada. \"Mantém\" significa escrever o mesmo símbolo lido; \"demais símbolos\" são os que não "
   "aparecem em outra linha do mesmo estado; regras de estados com σx valem para todas as letras e os dois "
   "sinais. A expansão completa, com as @DELTA@ transições, está em "
   "`docs/delta_l2sat_completa.csv`.")
code(r'''
# δ na forma compacta: estado atual, símbolo(s) lido(s), símbolo escrito, movimento e próximo estado.
def simbolos_da_regra(regra):
    if regra.rotulo_simbolos:
        return regra.rotulo_simbolos
    lista = " ".join(regra.simbolos)
    if len(regra.simbolos) > 6:
        return f"{regra.classe} ({len(regra.simbolos)} símbolos)"
    return lista if regra.classe in (lista, f"'{regra.simbolos[0]}'") else f"{regra.classe}: {lista}"


pd.DataFrame([(r.estado, simbolos_da_regra(r), r.escrita_desc, r.movimento, r.proximo) for r in definicao.REGRAS],
             columns=["estado atual", "símbolo lido", "símbolo escrito", "mov.", "próximo estado"])
''')

md(r"""
## 2.6 Aceitação, rejeição e complexidade

- **Aceita** somente quando a fase 3 termina sem encontrar par contraditório.
- **Rejeita** (i) na fase 1, ao primeiro símbolo inesperado, porque toda combinação inválida de estado e
  símbolo de $\Sigma \cup \{B\}$ leva a `q_rejeita`; e (ii) na fase 3, ao encontrar condenadas de $\ell$
  e de $\neg \ell$.
- **Símbolo fora de $\Sigma$:** não há transição, e a máquina para fora de $F$, o que é rejeição. Em
  entradas bem formadas, os invariantes da construção garantem que nunca falta transição.
- **Custo** ($N = |w|$, $m$ cláusulas, com $5m \le N \le 7m$): a fase 1 custa exatamente $2N + 2$ passos.
  Cada uma das $2m$ partidas faz no máximo $2m$ expansões, e cada expansão custa $O(N)$: a sub-rotina lê a
  origem, volta ao marcador e varre a fita uma vez, e achar a próxima ocorrência disparada é outra
  varredura. Logo, $\Omega(N^2) \le T(N) \le O(N^3)$. O limite superior é atingido: num anel de
  implicações com cláusulas repetidas, os passos ficam perto de $0{,}18\,N^3$ (testado no simulador). O
  espaço é de $N + 2$ células.

## 2.7 Diagrama de estados

Visão por fases: cada caixa é um estado ou grupo de estados. `q_rejeita` aparece duas vezes só para
evitar cruzamento de setas. O diagrama com todas as famílias de estados está em `docs/etapa3_definicao_formal.md`.
""")
code(r'''
# Diagrama de estados por fases, desenhado com matplotlib.
import matplotlib.pyplot as plt


def desenhar_diagrama_fases():
    """Desenha a visão por fases da MT. Caixas: estados ou grupos de estados; setas: passagens."""
    fig, ax = plt.subplots(figsize=(12, 5.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    estilo_caixa = dict(boxstyle="round,pad=0.45", facecolor="#f0efec", edgecolor="#898781", linewidth=1)
    caixas = {  # nome: (x, y, texto, cor da borda)
        "F1": (0.07, 0.50, "Fase 1: validação\nq0 … v7, v_retorna", None),
        "R1": (0.07, 0.12, "q_rejeita", "#d03b3b"),
        "BT": (0.27, 0.50, "p_busca_teste", None),
        "SUB": (0.55, 0.86, "Sub-rotina c_*\nlê a origem e dispara\no complemento", None),
        "PS": (0.55, 0.50, "p_busca_disparada", None),
        "FIM": (0.41, 0.26, "p_fim_*, p_limpa_*\ngrava n/d e limpa", None),
        "IF3": (0.27, 0.06, "p_inicia_fase3\n(#P vira #Q)", None),
        "F3C": (0.84, 0.86, "f3_confere", None),
        "R2": (0.97, 0.86, "q_rejeita", "#d03b3b"),
        "BC": (0.79, 0.06, "f3_busca_condenada", None),
        "ACE": (0.97, 0.06, "q_aceita", "#0ca30c"),
    }
    textos = {}
    for nome, (x, y, texto, cor) in caixas.items():
        estilo = dict(estilo_caixa, edgecolor=cor or "#898781", linewidth=2 if cor else 1)
        textos[nome] = ax.text(x, y, texto, ha="center", va="center", fontsize=9, bbox=estilo, color="#0b0b0b")
    setas = [  # (origem, destino, rótulo, curvatura, posição do rótulo na seta, deslocamento (dx, dy) do rótulo)
        ("F1", "R1", "malformada", 0, 0.5, (0, 0)), ("F1", "BT", "bem formada\n(escreve #P)", 0, 0.5, (0, -0.09)),
        ("BT", "SUB", "há ocorrência\nnão testada", 0, 0.5, (-0.06, 0.03)),
        ("SUB", "PS", "volta\ncom #P", 0.35, 0.5, (-0.045, 0)),
        ("PS", "SUB", "parceira\nvira origem", 0.35, 0.5, (0.05, 0)),
        ("PS", "FIM", "ponto fixo", 0, 0.5, (0, 0)), ("FIM", "BT", "próxima\npartida", 0, 0.5, (0, 0)),
        ("BT", "IF3", "todas\ntestadas", 0, 0.45, (0, 0)), ("IF3", "BC", "", 0, 0.5, (0, 0)),
        ("BC", "SUB", "condenada\nvira origem", 0, 0.3, (0, 0)), ("SUB", "F3C", "volta com #Q", 0, 0.5, (0, 0)),
        ("F3C", "R2", "ℓ e ¬ℓ\ncondenados", 0, 0.5, (0, 0.09)), ("F3C", "BC", "sem\ncontradição", 0, 0.5, (0, 0)),
        ("BC", "ACE", "nenhuma\nrestante", 0, 0.5, (0, 0.09)),
    ]
    fig.canvas.draw()   # posiciona as caixas para que as setas parem nas bordas
    for origem, destino, rotulo, curva, t, (dx, dy) in setas:
        a, b = textos[origem], textos[destino]
        ax.annotate("", xy=b.get_position(), xytext=a.get_position(),
                    arrowprops=dict(arrowstyle="-|>", color="#52514e", lw=1.2, shrinkA=0, shrinkB=0,
                                    patchA=a.get_bbox_patch(), patchB=b.get_bbox_patch(),
                                    connectionstyle=f"arc3,rad={curva}"))
        if rotulo:
            # Ponto da curva (Bézier quadrática do estilo arc3), calculado em coordenadas de tela.
            p1 = ax.transData.transform(a.get_position())
            p2 = ax.transData.transform(b.get_position())
            d = p2 - p1
            controle = (p1 + p2) / 2 + curva * numpy.array([d[1], -d[0]])
            ponto = (1 - t) ** 2 * p1 + 2 * t * (1 - t) * controle + t ** 2 * p2
            x, y = ax.transData.inverted().transform(ponto)
            ax.text(x + dx, y + dy, rotulo, ha="center", va="center", fontsize=7.5, color="#52514e",
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="#fcfcfb", edgecolor="none"))
    ax.set_title("Diagrama de estados da MT de L2SAT — visão por fases", fontsize=12, color="#0b0b0b")
    return fig


fig = desenhar_diagrama_fases()
plt.show()
''')

# ================================================================ 3. Implementação
md(r"""
# 3. IMPLEMENTAÇÃO

| Módulo | Conteúdo |
|---|---|
| `delta_l2sat.py` | a 7-upla (seção 2) |
| `maquina_turing.py` | classe `TuringMachine`: o simulador do template |
| `codificacao.py` | codificar, decodificar, validar e exibir fórmulas |
| `gerador_instancias.py` | instâncias aleatórias e construídas, com semente |
| `algoritmo_referencia.py` | 2-SAT convencional, só para conferência (seção 4) |
| `experimentos.py` | medição, ajustes e gráficos (seção 5) |

O simulador não contém nenhuma lógica de 2-SAT: ele só aplica $\delta$. Toda a decisão está nas
transições.

## 3.1 A classe `TuringMachine`
""")
escrever_modulo("src/maquina_turing.py", "SRC", r"""
- **Template:** `delta` (atributo de classe), `__init__(tape)`, `step()` → `keep_running` e
  `execute(step_limit=300000)` → `(accept, steps, final_tape)`. `MaquinaTuring` é outro nome da mesma
  classe. A anotação de tipo do template original lança `TypeError` e foi corrigida.
- **Fita infinita:** uma lista que cresce em blocos de brancos para os dois lados; `_origem` guarda onde
  fica a posição 0.
- **Um passo:** lê, consulta $\delta$, escreve, move a cabeça, troca de estado e soma 1 ao contador.
- **Parada:** `ACEITA`, `REJEITA`, `SEM_TRANSICAO` (símbolo fora de Σ, o que é rejeição) ou
  `INTERROMPIDA` (limite de passos atingido: resultado indeterminado; a execução pode continuar com um
  limite maior).
- **Desempenho:** `execute()` usa um laço otimizado que aplica a **mesma** $\delta$; os testes comparam
  o resultado com o de `step()` passo a passo. O histórico de passos é opcional.
""")
md(r"""
## 3.2 Funções auxiliares e gerador de instâncias
""")
escrever_modulo("src/codificacao.py", "SRC", r"""
`codificar` e `decodificar`; `validar_entrada` (o autômato da fase 1 escrito em Python, que informa o
motivo do erro, usado só para explicar resultados); `formula_para_texto`.
""")
escrever_modulo("src/gerador_instancias.py", "SRC", r"""
`gerar_instancia(família, n, m, semente, negativos)`, com as famílias `aleatoria`, `satisfativel`
(atribuição plantada), `insatisfativel` (núcleo contraditório mais ruído), `cadeia_sat` e `cadeia_insat`
(cadeias longas de implicação). As variáveis são as letras `a` … `z`. Com `negativos` $= t$, toda fórmula
tem exatamente $t$ literais negados, então $|w| = 5m + t$ é exato, e a mesma semente gera sempre a mesma
fórmula.
""")

md(r"""
## 3.3 Demonstração

**Uso do template e do limite de passos.** A fórmula é escrita no formato DIMACS (inteiros com sinal),
codificada e executada. Em seguida, uma execução é interrompida pelo limite e depois retomada.
""")
code(r'''
# Uso do template: TuringMachine(fita).execute() → (accept, steps, final_tape).
from codificacao import codificar, formula_de_inteiros, formula_para_texto
from gerador_instancias import FAMILIAS, gerar_instancia
from maquina_turing import MaquinaTuring, TuringMachine, executar_palavra

formula = formula_de_inteiros([[1, -2], [2, 1]])      # (a ∨ ¬b) ∧ (b ∨ a)
w = codificar(formula)
accept, steps, final_tape = TuringMachine(w).execute()
print(formula_para_texto(formula), "→", w)
print("accept =", accept, "| steps =", steps, "| fita final:", " ".join(final_tape))

mt = TuringMachine("(a|a)(-a|-a)")                     # a ∧ ¬a: interrompida em 100 passos e retomada
print("com limite 100:", mt.execute(step_limit=100)[:2], mt.status, "→ retomada:", mt.execute()[:2], mt.status)
''')
md("**Passo a passo.** Os 8 primeiros passos com `(a|-a)`: a fase 1 percorre a palavra para a direita. A "
   "célula sob a cabeça aparece entre colchetes.")
code(r'''
# Executa um passo de cada vez e mostra a configuração (estado e fita).
mt = TuringMachine("(a|-a)")
print(mt.configuracao())
for _ in range(8):
    mt.step()
    print(mt.configuracao())
''')
md("**Entradas de cada tipo.** A interpretação é lida na própria fita final: a fase 1 rejeita antes de "
   "escrever o marcador, e a fase 3 rejeita com `#Q` na fita.")
code(r'''
# Uma entrada de cada tipo: situação final, número de passos e interpretação.
exemplos = {
    "satisfatível": "(a|-b)(b|a)",
    "insatisfatível (cadeia de implicações)": "(a|b)(-a|c)(-b|c)(-c|d)(-d|-c)",
    "malformada (cláusula não fechada)": "(a|-b",
    "símbolo fora de Σ": "(2|-a)",
    "palavra vazia": "",
}
linhas = []
for tipo, palavra in exemplos.items():
    r = executar_palavra(palavra)
    linhas.append((tipo, palavra or "ε", r.status, r.passos, r.motivo))
pd.DataFrame(linhas, columns=["tipo", "entrada", "situação", "passos", "interpretação"])
''')

# ================================================================ 4. Testes
md(r"""
# 4. TESTES

A correção é verificada de três formas: casos escritos à mão, com justificativa; comparação com
algoritmos convencionais que não compartilham código com a MT; e testes do próprio simulador (passos,
fita, limite). O relatório completo, que inclui um teste de mutação, está em `docs/etapa5_testes.md`.
""")
escrever_modulo("src/algoritmo_referencia.py", "SRC", r"""
Grafo de implicação com componentes fortemente conexas (Kosaraju–Sharir) e força bruta. Eles servem
**apenas** para dizer qual deveria ser a resposta; a decisão é sempre da MT.
""")
escrever_modulo("tests/test_maquina_turing.py", "TESTES", r"""
@TESTES@ testes (`unittest`) sobre a tabela de casos, a 7-upla, o simulador (template, 1 passo por transição,
equivalência entre `step` e `execute`, expansão da fita, laço infinito detectado pelo limite), a
codificação, o gerador e a comparação com a referência.
""")
md(r"""
## 4.1 Execução dos testes

O resumo final deve indicar que todos passaram. No Colab, 3 testes são pulados (`skipped=3`): dois
comparam a máquina com arquivos de `docs/`, pasta que só existe no repositório, e um usa o módulo
`experimentos.py`, que só é gravado na seção 5.
""")
code(r'''
# Executa todos os testes automatizados.
import unittest

if TESTES not in sys.path:
    sys.path.insert(0, TESTES)
resultado_testes = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover(TESTES))
print("RESULTADO:", "todos os testes passaram ✓" if resultado_testes.wasSuccessful() else "HÁ TESTES FALHANDO ✗")
''')
md(r"""
## 4.2 Casos de teste: entrada, esperado, obtido e justificativa

Aceitação (A), rejeição de fórmulas insatisfatíveis (R) e entradas inválidas (I).
""")
code(r'''
# Executa cada caso da tabela e compara o resultado obtido com o esperado.
import test_maquina_turing as testes

casos = pd.DataFrame(testes.tabela_casos(),
                     columns=["id", "categoria", "entrada", "fórmula", "esperado", "obtido", "situação", "passos",
                              "ok", "justificativa", "interpretação"])
casos["entrada"] = casos["entrada"].replace("", "ε")
print(f"{casos['ok'].sum()} de {len(casos)} casos com o resultado esperado.")
casos[["id", "entrada", "esperado", "obtido", "situação", "passos", "justificativa"]]
''')
md(r"""
## 4.3 Comparação com o algoritmo de referência

50 instâncias de cada família (1 a 12 variáveis, 2 a 16 cláusulas) e 200 palavras aleatórias sobre
$\Sigma$, quase todas malformadas. A resposta da MT é comparada com a das componentes fortemente
conexas e, até 12 variáveis, também com a força bruta.
""")
code(r'''
# MT × referência (SCC e força bruta) em instâncias geradas e palavras aleatórias.
import random

from algoritmo_referencia import comparar_com_mt

rng = random.Random(2026)
linhas = []
for familia in FAMILIAS:
    palavras = [gerar_instancia(familia, rng.randint(1, 12), rng.randint(2, 16), rng.randrange(10**9)).palavra
                for _ in range(50)]
    r = comparar_com_mt(palavras)
    linhas.append((familia, r["total"], r["concordam"], r["divergem"]))
aleatorias = ["".join(rng.choice("()|-abc") for _ in range(rng.randint(0, 14))) for _ in range(200)]
r = comparar_com_mt(aleatorias)
linhas.append(("palavras aleatórias sobre Σ", r["total"], r["concordam"], r["divergem"]))
pd.DataFrame(linhas, columns=["origem", "execuções", "concordam", "divergem"])
''')

# ================================================================ 5. Análise de complexidade
md(r"""
# 5. ANÁLISE DE COMPLEXIDADE

## 5.1 Método

- **Medida principal:** o número de transições da MT (passos). O tempo em segundos é complementar.
- **Tamanhos:** 30 tamanhos de palavra, de @N_MIN@ a @N_MAX@ símbolos ($m = 2, \dots, 31$ cláusulas e
  $n = \min(m, 26)$ variáveis). Cada fórmula tem exatamente $m$ literais negados, então $|w| = 6m$ é o
  mesmo para todas as instâncias de um tamanho.
- **Séries:** `principal` (50% satisfatíveis e 50% insatisfatíveis, por construção), `aleatoria`
  (uniforme, com $m/n = 1$ até 26 variáveis) e `pior_caso` (cadeias longas de implicação).
- **Instâncias × execuções:** em cada tamanho, **20 instâncias** (fórmulas diferentes) e **10
  execuções** de cada uma. Como a MT é determinística, as 10 execuções dão o mesmo número de passos
  (isso é verificado); elas servem para medir o tempo, que varia. As barras de erro dos passos vêm,
  portanto, das 20 instâncias.
- **Limite de passos:** o dobro de uma cota superior teórica. Uma execução que o atingisse seria
  registrada como interrompida.
- **Ajustes:** potência $T \approx a N^b$ (regressão log-log, que estima o expoente $b$) e as
  referências $cN$, $cN^2$, $cN^3$ e $a e^{bN}$.

## 5.2 Gerador de instâncias e funções de medição
""")
escrever_modulo("src/experimentos.py", "SRC", r"""
As séries e os 30 tamanhos; `medir_execucao` (cronometra só o `execute()`); a agregação (média, desvio
padrão e IC 95%); o ajuste dos modelos de crescimento; o modelo de custo da seção 2.6; e os gráficos.
""")
md("**Os 30 tamanhos de palavra.** $m$ cláusulas, $n$ variáveis, $t$ literais negados e $|w| = 5m + t$.")
code(r'''
# Tabela dos tamanhos usados nas três séries.
import experimentos as ex
from codificacao import tamanho_palavra

tamanhos = pd.DataFrame([(m, n, ex.negativos_do_tamanho(m), tamanho_palavra(m, ex.negativos_do_tamanho(m)))
                         for n, m in ex.SERIES_PADRAO[0].tamanhos()],
                        columns=["m", "n", "t", "|w|"])
tamanhos.T
''')

md(r"""
## 5.3 Dados do experimento

O experimento completo (3 séries × 30 tamanhos × 20 instâncias × 10 execuções = @EXECS@ execuções) leva
cerca de @DURACAO@ minutos num computador comum (no Colab pode levar mais). `MODO` define de onde vêm
os dados:

- `"completo"` (padrão): repete o experimento inteiro. A MT é determinística e as sementes são fixas,
  então os passos e os expoentes saem iguais aos do experimento original; só os tempos em segundos mudam.
- `"carregar"`: usa o CSV do experimento completo publicado no repositório, em segundos. Se o
  download falhar, cai para `"rapido"`.
- `"rapido"`: roda agora uma versão reduzida (4 instâncias, 1 execução), só para demonstração.
""")
code(r'''
# Origem dos dados: "completo", "carregar" ou "rapido".
MODO = "completo"
''')
md("A célula seguinte obtém os dados e confere a execução: determinismo, concordância com a referência e "
   "execuções interrompidas.")
code(r'''
# Obtém os dados conforme MODO e confere a execução.
import dataclasses
import urllib.request

CSV_COMPLETO = os.path.join(RESULTADOS, "dados_experimentais.csv")


def obter_dados(modo):
    """Devolve o DataFrame de execuções (uma linha por execução) segundo o modo escolhido."""
    if modo == "carregar" and not os.path.exists(CSV_COMPLETO):
        try:
            urllib.request.urlretrieve(URL_DADOS, CSV_COMPLETO)
        except Exception as erro:
            print(f"Não foi possível baixar o CSV ({erro}); rodando a versão reduzida.")
            modo = "rapido"
    if modo == "carregar":
        return ex.carregar_dados(CSV_COMPLETO)
    series = [dataclasses.replace(s, instancias=4, execucoes=1) for s in ex.SERIES_PADRAO] \
        if modo == "rapido" else list(ex.SERIES_PADRAO)
    pasta = os.path.join(RESULTADOS, modo)
    ex.executar_experimento(series, pasta, progresso=print)
    return ex.carregar_dados(os.path.join(pasta, "dados_experimentais.csv"))


df = obter_dados(MODO)
resumo = ex.resumo_por_tamanho(df)
inst = ex.trabalho_por_instancia(ex.por_instancia(df))
print(f"execuções: {len(df)} | instâncias: {len(inst)} | tamanhos por série: {resumo['tamanho'].nunique()}")
print(f"determinismo: {int(resumo['deterministico'].sum())} de {len(resumo)} grupos com passos idênticos nas repetições")
print(f"concordância com a referência: {100 * df['concorda'].mean():.2f}% | "
      f"interrompidas: {int(resumo['interrompidas'].sum())}")
''')
md("**Média de passos por tamanho**, nas três séries. A tabela completa, com desvio padrão, IC 95% e tempo, "
   "está em `resultados/resumo_por_tamanho.csv`.")
code(r'''
# Média de passos: uma linha por tamanho, uma coluna por série.
tabela = resumo.pivot_table(index=["tamanho", "m"], columns="serie", values="passos_media")[list(ex.NOMES)]
tabela.columns = [ex.NOMES[c] for c in tabela.columns]
for coluna in tabela.columns:
    tabela[coluna] = tabela[coluna].map(lambda v: f"{v:,.0f}".replace(",", "."))
tabela
''')

md(r"""
## 5.4 Gráfico 1 — Passos × tamanho da entrada

Média de passos por tamanho; as barras de erro são o desvio padrão entre as 20 instâncias.

**O que observar:** o crescimento é claramente mais que linear nas três séries. A dispersão é grande nas
séries principal e aleatória, porque fórmulas do mesmo tamanho exigem trabalhos muito diferentes, e
regular no pior caso.
""")
code(r'''
# Gráfico 1.
ex.estilo_graficos()
fig = ex.grafico_passos(resumo)
plt.show()
''')
md(r"""
## 5.5 Gráfico 2 — Identificação do padrão de crescimento

Em escala log-log, uma potência $N^b$ aparece como uma reta de inclinação $b$, e uma exponencial como
uma curva cada vez mais íngreme.

**O que observar:** os pontos formam retas, e a exponencial se afasta deles. A inclinação está entre 2
e 3.
""")
code(r'''
# Gráfico 2.
fig = ex.grafico_comparacao(resumo)
plt.show()
''')
md(r"""
**Tabela de ajustes.** O expoente $b$ estimado (com IC 95%) e o erro relativo médio de cada modelo. Os
intervalos de confiança ficam inteiramente **entre @IC_MIN@ e @IC_MAX@**; os modelos linear e exponencial erram muito;
entre os expoentes fixos, $N^2$ descreve melhor a série aleatória e $N^3$ o pior caso.
""")
code(r'''
# Expoente da potência livre e erro relativo médio de cada modelo, por série.
ajustes = ex.tabela_ajustes(resumo)
pd.DataFrame({
    "série": ajustes["serie"],
    "expoente b": ajustes["expoente_b"].round(2),
    "IC 95%": [f"[{a:.2f}; {b:.2f}]" for a, b in zip(ajustes["ic95_b_inf"], ajustes["ic95_b_sup"])],
    "erro c·N": ajustes["mape_linear"].map("{:.0%}".format),
    "erro c·N²": ajustes["mape_quadratico"].map("{:.0%}".format),
    "erro c·N³": ajustes["mape_cubico"].map("{:.0%}".format),
    "erro a·e^(bN)": ajustes["mape_exponencial"].map("{:.0%}".format),
})
''')
md(r"""
## 5.6 Gráfico 3 — Tempo de execução

Tempo em segundos (mediana das 10 execuções de cada instância).

**O que observar:** as curvas têm a mesma forma das de passos. O tempo é proporcional ao número de
transições (cerca de @NS_PASSO@ nanossegundos por passo neste simulador): ele mede a velocidade do Python, não
a complexidade da máquina.
""")
code(r'''
# Gráfico 3.
fig = ex.grafico_tempo(resumo)
plt.show()
''')
md(r"""
## 5.7 Gráfico 4 — Por que cada série cresce como cresce

Para cada instância, contamos em Python, **sem executar a MT**, quantas vezes ela chamará a sub-rotina
(partidas, expansões e conferências) e ajustamos $T \approx (\alpha P + \beta E + \gamma Q)\,N + 2N + 2$, com $P$ partidas, $E$ expansões e
$Q$ conferências da fase 3 (o custo previsto na seção 2.6). Se a análise teórica estiver certa, os pontos caem sobre a diagonal.
""")
code(r'''
# Gráfico 4.
fig = ex.grafico_modelo_custo(inst)
plt.show()
''')
md(r"""
**Coeficientes do modelo.** Eles têm significado: $\alpha \approx @ALFA@$ varreduras da fita por partida,
$\beta \approx @BETA@$ por expansão e $\gamma \approx @GAMA@$ por conferência. O que diferencia as
séries é quantas ocorrências cada partida alcança ($E_s$, expansões por partida).
""")
code(r'''
# Coeficientes ajustados e crescimento das expansões por partida em cada série.
ajuste = ex.ajustar_modelo_custo(inst)
print(f"α = {ajuste['alfa']:.2f}   β = {ajuste['beta']:.2f}   γ = {ajuste['gama']:.2f}   "
      f"R² = {ajuste['r2']:.5f}   erro mediano = {100 * ajuste['erro_relativo_mediano']:.1f}%")
mecanismo = ex.mecanismo_por_serie(inst)
pd.DataFrame({"série": mecanismo["serie"],
              "E_s no maior tamanho": mecanismo["E_por_partida_maior_m"].round(1),
              "E_s cresce como m^": mecanismo["expoente_E_por_partida_em_m"].round(2),
              "passos crescem como N^": mecanismo["expoente_passos_em_N"].round(2)})
''')
md(r"""
## 5.8 Tabela comparativa: complexidade teórica × resultado empírico

Valores do experimento completo.

| Aspecto | Complexidade teórica | Resultado empírico |
|---|---|---|
| **Tempo** | 2-SAT: $O(n + m)$ numa máquina RAM. Esta MT: $\Omega(N^2)$ a $O(N^3)$, atingido no pior caso (seção 2.6) | $N^{@EXP_ALE@}$ (aleatória), $N^{@EXP_PRI@}$ (principal), $N^{@EXP_PIOR@}$ (pior caso; @EXP_FIM@ nos 15 maiores tamanhos) |
| **Crescimento** | polinomial | polinomial, entre quadrático e cúbico; linear e exponencial rejeitados (erros de @ERRO_MIN@ a @ERRO_MAX@) |
| **Modelo computacional** | MT de fita única: cada acesso à memória é uma varredura | o modelo de custo explica os passos com $R^2 = @R2_V@$; o tempo em segundos é proporcional aos passos |
| **Observações** | a teoria dá a faixa, mas não onde cada tipo de instância cai | no maior tamanho, insatisfatíveis custam @RAZAO_PRI@ vezes mais (principal) e @RAZAO_PIOR@ vezes (pior caso); nenhuma execução interrompida; 100% de concordância com a referência |
""")

# ================================================================ 6. Discussão
md(r"""
# 6. DISCUSSÃO

**Padrão de crescimento.** Polinomial, entre quadrático e cúbico: $N^{@EXP_ALE@}$ na série aleatória,
$N^{@EXP_PRI@}$ na principal e $N^{@EXP_PIOR@}$ no pior caso. Os modelos linear e exponencial foram
rejeitados pelos dados.

**Teoria × prática.** 2-SAT é linear numa RAM, mas a MT precisa de $\Omega(N^2)$ a $O(N^3)$ passos,
porque cada operação elementar vira varreduras da fita: ler a origem e voltar ao marcador custa $O(N)$,
achar a próxima ocorrência disparada custa $O(N)$, e a alcançabilidade é calculada a partir de cada uma
das $2m$ ocorrências. O modelo de custo derivado da definição formal explica os passos medidos quase
exatamente. O expoente do pior caso ajustado à faixa toda (@EXP_PIOR@) fica abaixo de 3 porque, nos
tamanhos pequenos, o termo quadrático ainda pesa; nos 15 maiores tamanhos o expoente local é @EXP_FIM@,
praticamente cúbico, e um anel com cláusulas repetidas chega a $T(N) \approx 0{,}18\,N^3$.

**Satisfatíveis × insatisfatíveis.** No maior tamanho, as instâncias insatisfatíveis custam @RAZAO_PRI@
vezes mais na série principal e @RAZAO_PIOR@ vezes no pior caso: os literais condenados alcançam cadeias
longas e a fase 3 ainda precisa conferir cada um deles.

**Dificuldades encontradas.**
1. Tarjan e Kosaraju não cabem numa fita, por dependerem de pilha, recursão e acesso direto. A solução
   foi decidir o mesmo critério por marcação, com demonstração de correção.
2. Reconhecer o complemento de um literal distante na fita: a letra e o sinal de origem ficam guardados no
   estado (52 combinações), e uma só varredura compara a letra de cada ocorrência.
3. Literal positivo não tem célula de sinal: as marcas passaram para o delimitador que o precede.
4. Sub-rotina sem pilha de chamadas: o marcador `#P`/`#Q` virou o endereço de retorno.
5. Tamanho exato das palavras: como o `-` muda o tamanho, o gerador fixa o número de literais negados.
6. $\delta$ com @DELTA@ transições: construída por regras, com as tabelas geradas do próprio código.
7. Tempo de simulação, com até @MAX_PASSOS@ milhões de passos por execução: laço otimizado, e @EXECS@
   execuções em cerca de @DURACAO@ minutos.
8. A série aleatória saiu @PCT_SAT_ALE@ satisfatível, porque o limiar $m/n = 1$ é assintótico (Bollobás et al.,
   2001). A proporção equilibrada foi garantida pela série principal.

**Limitações.** No máximo 26 variáveis (as letras a–z), com tamanhos até @N_MAX@ símbolos; razão $m/n$
fixa em 1 (e limitada pelas 26 letras); pior caso construído, não demonstrado; tempos medidos num único
computador.
""")

# ================================================================ 7. Conclusão
md(r"""
# 7. CONCLUSÃO

**Resultados alcançados.**
- Uma MT de fita única, com @Q@ estados, @GAMMA@ símbolos de fita e @DELTA@ transições, que decide
  $L_{2SAT}$ sobre variáveis a–z e negação `-`, com prova de correção.
- Implementação fiel ao template, com fita infinita, contador de passos e limite de passos.
- @TESTES@ testes e 100% de concordância com algoritmos independentes.
- @EXECS@ execuções mostrando crescimento polinomial entre $N^{@EXP_ALE@}$ e $N^{@EXP_PIOR@}$, explicado
  pelo modelo de custo teórico.

**Principais aprendizados.**
1. Decidir o mesmo critério de um algoritmo não é executar o algoritmo: foi preciso provar que o novo
   procedimento é correto.
2. Técnicas de programação de MT (armazenamento no estado, múltiplas trilhas, marcadores) tornam viável
   uma máquina não trivial.
3. O modelo de computação tem custo: o que é linear numa RAM vira polinomial de grau maior numa fita.
4. A análise empírica exige separar instâncias de execuções e estimar o padrão a partir dos dados.

**Melhorias futuras.** Testar cada literal uma só vez e parar antecipadamente, para gastar menos
passos; comparar com uma versão de várias fitas; usar um simulador mais rápido para medir tamanhos
maiores; explorar outras razões $m/n$.
""")

# ================================================================ 8. Referências
md(r"""
# 8. REFERÊNCIAS

ASPVALL, B.; PLASS, M. F.; TARJAN, R. E. A linear-time algorithm for testing the truth of certain
quantified boolean formulas. *Information Processing Letters*, v. 8, n. 3, p. 121–123, 1979.

BOLLOBÁS, B.; BORGS, C.; CHAYES, J. T.; KIM, J. H.; WILSON, D. B. The scaling window of the 2-SAT
transition. *Random Structures & Algorithms*, v. 18, n. 3, p. 201–256, 2001.

EVEN, S.; ITAI, A.; SHAMIR, A. On the complexity of timetable and multicommodity flow problems.
*SIAM Journal on Computing*, v. 5, n. 4, p. 691–703, 1976.

HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. *Introduction to Automata Theory, Languages, and
Computation*. 3. ed. Boston: Addison-Wesley, 2006.

KROM, M. R. The decision problem for a class of first-order formulas in which all disjunctions are
binary. *Zeitschrift für mathematische Logik und Grundlagen der Mathematik*, v. 13, p. 15–20, 1967.

SHARIR, M. A strong-connectivity algorithm and its applications in data flow analysis.
*Computers & Mathematics with Applications*, v. 7, n. 1, p. 67–72, 1981.

SIPSER, M. *Introdução à Teoria da Computação*. Tradução da 2. ed. norte-americana. São Paulo:
Thomson Learning, 2007.

TARJAN, R. E. Depth-first search and linear graph algorithms. *SIAM Journal on Computing*, v. 1, n. 2,
p. 146–160, 1972.
""")


# ================================================================ gravação
def linhas_fonte(texto: str):
    partes = texto.split("\n")
    return [l + "\n" for l in partes[:-1]] + [partes[-1]]


def main() -> None:
    # Requisito do enunciado: texto explicativo em Markdown antes de cada célula de código.
    for k in range(1, len(celulas)):
        if celulas[k][0] == "code" and celulas[k - 1][0] == "code":
            raise SystemExit(f"Célula de código sem Markdown antes: {celulas[k][1].splitlines()[0]!r}")
    cells = []
    for i, (tipo, texto) in enumerate(celulas):
        base = {"cell_type": tipo, "id": f"{tipo[0]}{i:03d}", "metadata": {}, "source": linhas_fonte(texto)}
        if tipo == "code":
            base.update({"execution_count": None, "outputs": []})
        cells.append(base)
    nb = {
        "cells": cells,
        "metadata": {
            "colab": {"provenance": [], "toc_visible": True, "name": "L2SAT_Maquina_de_Turing.ipynb"},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    with open(DESTINO, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n_code = sum(1 for t, _ in celulas if t == "code")
    print(f"Gerado: {os.path.relpath(DESTINO, RAIZ)} ({len(celulas)} células: {n_code} de código, "
          f"{len(celulas) - n_code} de texto)")


if __name__ == "__main__":
    main()
