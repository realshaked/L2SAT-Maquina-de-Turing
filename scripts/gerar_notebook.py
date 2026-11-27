"""
Gera notebook/L2SAT_Maquina_de_Turing.ipynb a partir de src/, tests/ e docs/.

O código do notebook é o MESMO de src/ e tests/: cada módulo é dividido nos marcadores
'# %% Título' (formato percent) e cada parte vira uma célula '%%writefile' precedida de uma
explicação em Markdown. Os textos teóricos vêm dos documentos das Etapas 2 a 6 em docs/.

Uso (na raiz do projeto):
    python scripts/gerar_notebook.py          # gera o notebook sem saídas
    python scripts/executar_notebook.py       # executa-o do início ao fim e grava as saídas
"""
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "notebook", "L2SAT_Maquina_de_Turing.ipynb")

# Usuário e repositório no GitHub (usados no selo do Colab e no endereço dos dados do experimento).
USUARIO_GITHUB = "realshaked"
REPOSITORIO = "L2SAT-Maquina-de-Turing"
URL_REPO = f"https://github.com/{USUARIO_GITHUB}/{REPOSITORIO}"
URL_COLAB = f"https://colab.research.google.com/github/{USUARIO_GITHUB}/{REPOSITORIO}/blob/main/notebook/L2SAT_Maquina_de_Turing.ipynb"
URL_DADOS = f"https://raw.githubusercontent.com/{USUARIO_GITHUB}/{REPOSITORIO}/main/resultados/dados_experimentais.csv"

celulas = []


def md(texto: str) -> None:
    celulas.append(("markdown", texto.strip("\n")))


def code(texto: str) -> None:
    celulas.append(("code", texto.strip("\n")))


# ---------------------------------------------------------------- textos dos documentos
def ler_doc(nome: str) -> str:
    with open(os.path.join(RAIZ, "docs", nome), encoding="utf-8") as f:
        return f.read()


def secao(texto: str, titulo: str, nivel: int = 2, preambulo: bool = False) -> str:
    """Conteúdo da seção cujo cabeçalho (do nível dado) contém `titulo`, sem o cabeçalho.
    Com preambulo=True, só o texto antes da primeira subseção."""
    linhas = texto.split("\n")
    inicio = next(i for i, l in enumerate(linhas) if l.startswith("#" * nivel + " ") and titulo in l)
    limite = nivel + 1 if preambulo else nivel
    fim = next((j for j in range(inicio + 1, len(linhas))
                if re.match(rf"^#{{1,{limite}}}\s", linhas[j])), len(linhas))
    return "\n".join(linhas[inicio + 1:fim])


def limpar(texto: str, subir: int = 0) -> str:
    """Adapta texto de docs/ ao notebook: remove tabelas geradas, imagens, diagramas Mermaid e
    numeração de subseções; links relativos viram texto simples; `subir` reduz o nível dos títulos."""
    texto = re.sub(r"<!-- GERADO:(\w+) -->.*?<!-- /GERADO:\1 -->\n?", "", texto, flags=re.S)
    texto = re.sub(r"```mermaid.*?```\n?", "", texto, flags=re.S)
    saida = []
    for linha in texto.split("\n"):
        if re.match(r"^!\[[^\]]*\]\([^)]*\)\s*$", linha) or linha.strip() == "---":
            continue
        m = re.match(r"^(#+)\s+(?:\d+(?:\.\d+)*\.?\s+)?(.*)$", linha)
        if m:
            linha = "#" * max(2, len(m.group(1)) - subir) + " " + m.group(2)
        linha = re.sub(r"\[([^\]]+)\]\((?!https?:)[^)]+\)", r"\1", linha)
        saida.append(linha)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(saida)).strip()


def doc(nome: str, titulo: str, nivel: int = 2, preambulo: bool = False, subir: int = 0) -> str:
    return limpar(secao(ler_doc(nome), titulo, nivel, preambulo), subir)


# ---------------------------------------------------------------- código dos módulos
def partes(caminho_relativo: str):
    """Divide o arquivo nos marcadores '# %% Título'. Retorna [(título, texto)];
    a concatenação das partes reconstrói o arquivo."""
    with open(os.path.join(RAIZ, caminho_relativo), encoding="utf-8") as f:
        linhas = f.read().rstrip("\n").split("\n")
    cortes = [i for i, l in enumerate(linhas) if l.startswith("# %% ")]
    blocos = [(None, linhas[:cortes[0]])] + [
        (linhas[c][5:], linhas[c:(cortes[k + 1] if k + 1 < len(cortes) else len(linhas))])
        for k, c in enumerate(cortes)]
    return [(titulo, "\n".join(bloco)) for titulo, bloco in blocos]


def escrever_modulo(caminho_relativo: str, pasta_var: str, explicacoes: dict, titulo_cabecalho: str) -> None:
    """Uma célula %%writefile por parte do módulo, cada uma precedida de explicação."""
    nome = os.path.basename(caminho_relativo)
    for k, (titulo, texto) in enumerate(partes(caminho_relativo)):
        titulo = titulo or titulo_cabecalho
        md(f"**`{nome}` — {titulo}.** {explicacoes[titulo]}")
        magica = "%%writefile" if k == 0 else "%%writefile -a"
        code(f"{magica} {{{pasta_var}}}/{nome}\n{texto}")


# ================================================================ conteúdo do notebook
md(rf"""
# Implementação e Análise de Máquinas de Turing — L2SAT

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)]({URL_COLAB})

**Linguagem:** L2SAT — fórmulas booleanas na forma normal conjuntiva com duas literais por cláusula que são satisfatíveis.

**Integrantes:**
- _Nome do integrante 1_ — _matrícula_
- _Nome do integrante 2_ — _matrícula_
- _Nome do integrante 3_ — _matrícula_

**Repositório:** {URL_REPO}

### Sumário
1. Introdução
2. Definição formal da Máquina de Turing
3. Implementação
4. Testes
5. Análise de complexidade
6. Discussão
7. Conclusão
8. Referências
""")

md(r"""
## Como usar este notebook

1. No Colab, use **Ambiente de execução → Executar tudo** (ou `Ctrl+F9`). O notebook roda do início ao
   fim sem nenhuma instalação: ele usa apenas `numpy`, `pandas` e `matplotlib`, que já vêm no Colab.
2. As células `%%writefile` gravam os módulos Python em `src/` e os testes em `tests/`. Assim, o código
   mostrado aqui é exatamente o código executado, idêntico ao do repositório.
3. Na seção 5, a variável `MODO` define de onde vêm os dados do experimento. O padrão, `"carregar"`,
   usa os dados do experimento completo (18.000 execuções) e leva segundos. `"rapido"` roda uma
   versão reduzida em poucos minutos; `"completo"` repete o experimento inteiro (cerca de 2 horas ou
   mais no Colab).
4. Referências como "Etapa 3, Seção 5" remetem aos textos de cada etapa do projeto, na pasta `docs/`
   do repositório. Este notebook reúne o conteúdo deles.
""")

code(rf'''
# Configuração do ambiente: pastas do projeto e caminho de importação dos módulos.
# No Colab, o notebook roda em /content; localmente, dentro da pasta notebook/ do repositório.
import os
import sys

RAIZ = os.path.abspath("..") if os.path.basename(os.getcwd()) == "notebook" else os.getcwd()
SRC = os.path.join(RAIZ, "src")                  # módulos Python (escritos pelas células %%writefile)
TESTES = os.path.join(RAIZ, "tests")             # testes automatizados
RESULTADOS = os.path.join(RAIZ, "resultados")    # dados e gráficos dos experimentos
for pasta in (SRC, TESTES, RESULTADOS):
    os.makedirs(pasta, exist_ok=True)
if SRC not in sys.path:
    sys.path.insert(0, SRC)                      # permite "import maquina_turing" etc.

# Dados do experimento completo publicados no GitHub (usados na seção 5 quando MODO = "carregar").
URL_DADOS = "{URL_DADOS}"
print("Pastas criadas:", ", ".join(os.path.relpath(p, RAIZ) for p in (SRC, TESTES, RESULTADOS)))
''')

code(r'''
# Bibliotecas: apenas numpy, pandas e matplotlib (já instaladas no Colab).
# Num computador sem elas, instale com:  pip install -r requirements.txt
import platform

import matplotlib
import numpy
import pandas as pd

print("Python    ", platform.python_version())
print("numpy     ", numpy.__version__)
print("pandas    ", pd.__version__)
print("matplotlib", matplotlib.__version__)

pd.set_option("display.max_rows", 200)        # mostra tabelas longas por inteiro
pd.set_option("display.max_colwidth", 160)    # não corta textos das tabelas
''')

# ---------------------------------------------------------------- 1. Introdução
md("# 1. INTRODUÇÃO\n\n" + doc("etapa2_fundamentacao.md", "1. Introdução", subir=1))

# ---------------------------------------------------------------- 2. Definição formal
md("# 2. DEFINIÇÃO FORMAL DA MÁQUINA DE TURING\n\n"
   "Esta seção define o problema, a codificação das entradas, a linguagem L2SAT e a estratégia de "
   "solução, e então apresenta a Máquina de Turing: descrição de alto nível, 7-upla completa, estados, "
   "alfabetos, função de transição e diagrama de estados.")
md("## 2.1 Definição do problema\n\n" + doc("etapa2_fundamentacao.md", "2. Definição do problema"))
md("## 2.2 Codificação das entradas\n\n" + doc("etapa2_fundamentacao.md", "3. Codificação da entrada"))
md("## 2.3 A linguagem L2SAT\n\n" + doc("etapa2_fundamentacao.md", "4. A linguagem L2SAT"))
md("## 2.4 Estratégias de solução conhecidas\n\n" + doc("etapa2_fundamentacao.md", "5. Estratégias conhecidas"))
md("## 2.5 Grafo de implicação e componentes fortemente conexas\n\n"
   + doc("etapa2_fundamentacao.md", "6. Grafo de implicação"))
md("## 2.6 Estratégia escolhida para a Máquina de Turing\n\n"
   + doc("etapa2_fundamentacao.md", "7. Estratégia escolhida"))
md("## 2.7 Descrição de alto nível da Máquina de Turing\n\n"
   + doc("etapa3_definicao_formal.md", "1. Descrição de alto nível"))
md("## 2.8 A 7-upla $M = (Q, \\Sigma, \\Gamma, \\delta, q_0, B, F)$\n\n"
   + doc("etapa3_definicao_formal.md", "2. A 7-upla", preambulo=True)
   + "\n\nA 7-upla está escrita como **dados** no módulo `delta_l2sat.py`, gravado pelas células "
     "abaixo. As tabelas de estados, de $\\Gamma$ e de $\\delta$ que vêm em seguida são geradas a "
     "partir dessas mesmas estruturas. Por isso, a definição apresentada e a máquina executada são, "
     "por construção, a mesma.")

EXPLICA_DELTA = {
    "Cabeçalho e tipos": "O módulo começa pelos tipos. Estados e símbolos são cadeias de caracteres, e "
                         "$\\delta$ é um dicionário que associa (estado, símbolo lido) a "
                         "(próximo estado, símbolo escrito, movimento).",
    "Alfabetos Σ e Γ e o branco B": "$\\Sigma$ tem os 7 símbolos da codificação. $\\Gamma$ acrescenta as "
        "versões marcadas: sinais com marcas de propagação (`f`, `e`) e de papel (`s`, `c`), "
        "delimitadores com o resultado do teste (`n`, `d`), bits já comparados (`0*`, `1*`) e os "
        "marcadores de início `#P` e `#Q`. Cada combinação é um único símbolo de $\\Gamma$ (técnica de "
        "múltiplas trilhas).",
    "Estados Q, estado inicial q0 e estados de aceitação F": "Cada estado recebe uma descrição (fase, "
        "finalidade, quando é acessado, quando sai), usada para gerar a tabela de estados. Estados com "
        "sufixo σ ou β guardam um sinal ou um bit no controle finito e valem por dois.",
    "Função de transição δ": "$\\delta$ é construída por **regras**: cada regra vale para um estado e uma "
        "classe de símbolos (por exemplo, \"demais símbolos: mantém e move para a direita\"). O "
        "construtor expande cada regra em transições individuais e recusa duplicatas, o que garante o "
        "determinismo. As regras seguem as fases da descrição de alto nível: validação, propagação, "
        "sub-rotina de comparação e conferência.",
    "Verificação estrutural da 7-upla": "Confere propriedades que toda 7-upla deve ter: $\\Sigma \\subset "
        "\\Gamma$, $B \\in \\Gamma \\setminus \\Sigma$, estados e símbolos válidos, movimentos L/R, estados "
        "de parada sem transições e fase de validação total sobre $\\Sigma \\cup \\{B\\}$.",
    "Apresentação: tabelas e diagrama gerados da 7-upla": "Funções que geram, a partir das próprias "
        "estruturas, o significado de cada símbolo de $\\Gamma$, as tabelas de estados e de regras, o CSV "
        "da $\\delta$ completa e o diagrama Mermaid usado na documentação do repositório.",
}
escrever_modulo("src/delta_l2sat.py", "SRC", EXPLICA_DELTA, "Cabeçalho e tipos")

md("Com o módulo gravado, importamos a definição e conferimos a estrutura da 7-upla.")
code(r'''
# Importa a definição formal (a 7-upla) e confere suas propriedades estruturais.
import delta_l2sat as definicao

print(definicao.resumo())
problemas = definicao.verificar_estrutura()
print("Verificação estrutural:", "OK (nenhum problema encontrado)" if not problemas else problemas)
print("q0 =", definicao.Q0, "| B =", repr(definicao.BRANCO), "| F =", set(definicao.F))
''')

md("### Estados ($Q$)\n\n" + doc("etapa3_definicao_formal.md", "2.1 Estados", nivel=3)
   .replace("as 41 linhas da tabela", "as 41 linhas da tabela abaixo"))
code(r'''
# Tabela de estados gerada da própria definição: fase, finalidade, acesso e saída de cada estado.
estados = pd.DataFrame(
    [(nome, *descricao) for nome, descricao in definicao.DESCRICAO_ESTADOS.items()],
    columns=["estado", "fase", "finalidade", "quando é acessado", "quando sai (transição)"],
)
estados
''')

md("### Alfabeto da fita ($\\Gamma$)\n\nCada símbolo de $\\Gamma$, se pertence a $\\Sigma$ e o seu "
   "significado. Os símbolos com mais de um caractere (como `-fc`) ocupam **uma** célula da fita.")
code(r'''
# Alfabeto da fita Γ: 32 símbolos, dos quais os 7 de Σ.
gamma = pd.DataFrame(
    [(x, "sim" if x in definicao.SIGMA else "não", definicao.significado(x)) for x in definicao.GAMMA],
    columns=["símbolo", "∈ Σ?", "significado"],
)
gamma
''')

md("### Função de transição ($\\delta$)\n\n" + doc("etapa3_definicao_formal.md", "2.3 Função de transição", nivel=3))
code(r'''
# Forma compacta de δ: uma linha por regra (estado atual + classe de símbolos lidos).
def simbolos_da_regra(regra):
    """Classe de símbolos de uma regra, listando os símbolos quando são poucos."""
    lista = " ".join(regra.simbolos)
    if len(regra.simbolos) > 6:
        return f"{regra.classe} ({len(regra.simbolos)} símbolos)"
    return lista if regra.classe in (lista, f"'{regra.simbolos[0]}'") else f"{regra.classe}: {lista}"


regras = pd.DataFrame(
    [(r.estado, simbolos_da_regra(r), r.escrita_desc, r.movimento, r.proximo) for r in definicao.REGRAS],
    columns=["estado atual", "símbolo lido", "símbolo escrito", "mov.", "próximo estado"],
)
print(f"{len(regras)} regras compactas, que se expandem em {len(definicao.DELTA)} transições.")
regras
''')
md("A expansão completa tem uma linha por par (estado, símbolo). Abaixo, as primeiras linhas; a tabela "
   "inteira está em `docs/delta_l2sat_completa.csv` no repositório.")
code(r'''
# δ completa: uma linha por transição δ(q, X) = (p, Y, D).
delta_completa = pd.DataFrame(
    definicao.linhas_delta(),
    columns=["estado atual", "símbolo lido", "símbolo escrito", "movimento", "próximo estado"],
)
print(len(delta_completa), "transições ao todo.")
delta_completa.head(15)
''')

md("## 2.9 Aceitação, rejeição e casos especiais\n\n" + doc("etapa3_definicao_formal.md", "3. Aceitação"))
md("## 2.10 Invariantes da construção\n\n" + doc("etapa3_definicao_formal.md", "4. Invariantes"))
md("## 2.11 Parada e complexidade da máquina\n\n" + doc("etapa3_definicao_formal.md", "5. Parada e complexidade"))
md(r"""
## 2.12 Diagrama de estados

A figura a seguir mostra a máquina **por fases**: cada caixa é um estado ou um grupo de estados, e cada
seta é uma passagem entre eles. O estado `q_rejeita` aparece duas vezes só para evitar cruzamento de
setas. O diagrama completo, com os 51 estados e gerado diretamente de $\delta$, está em
`docs/etapa3_definicao_formal.md`.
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
        "MP": (0.27, 0.86, "p_marca_partida", None),
        "SUB": (0.55, 0.86, "Sub-rotina c_*\ndispara o complemento\nda origem", None),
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
        ("BT", "MP", "há ocorrência\nnão testada", 0, 0.5, (0, 0)), ("MP", "SUB", "", 0, 0.5, (0, 0)),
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
md("## 2.13 Simplificações adotadas\n\n" + doc("etapa3_definicao_formal.md", "8. Simplificações"))

# ---------------------------------------------------------------- 3. Implementação
md("# 3. IMPLEMENTAÇÃO\n\n" + doc("etapa4_implementacao.md", "1. Organização dos módulos"))
md("## 3.1 A classe `TuringMachine`\n\n" + doc("etapa4_implementacao.md", "2. A classe"))

EXPLICA_MT = {
    "Cabeçalho e situações de execução": "Docstring com o template do professor, importações, as quatro "
        "situações possíveis de uma execução (`ACEITA`, `REJEITA`, `SEM_TRANSICAO`, `INTERROMPIDA`) e o "
        "formato de cada registro do histórico.",
    "Classe TuringMachine: a 7-upla e a inicialização": "A classe segue o template. $\\delta$, o estado "
        "inicial, $F$, o estado de rejeição e o branco são atributos de classe (por padrão, a máquina de "
        "L2SAT). O construtor coloca a palavra na fita, a cabeça na primeira célula e o estado em $q_0$.",
    "Fita infinita e cabeça de leitura/escrita": "A fita é uma lista que cresce em blocos de brancos para "
        "os dois lados. `_origem` guarda o índice da posição 0, de modo que `head = _cabeca − _origem` "
        "continua correto mesmo depois de a fita crescer à esquerda. `final_tape` devolve a fita sem os "
        "brancos das pontas, e `configuracao` mostra a célula sob a cabeça entre colchetes.",
    "Execução passo a passo: step() e execute()": "`step()` aplica exatamente uma transição: lê, consulta "
        "$\\delta$, escreve, move, troca de estado e soma 1 ao contador de passos. `execute()` repete até a "
        "parada ou até `step_limit`. Se o limite for atingido, a situação é `INTERROMPIDA` (resultado "
        "indeterminado), e a execução pode continuar com um limite maior.",
    "Execução rápida: a mesma δ com menos operações por passo": "Para os experimentos, `execute()` usa um "
        "laço que aplica a **mesma** $\\delta$, pré-organizada por estado (uma consulta a dicionário por "
        "passo). Só muda a velocidade da simulação; a equivalência com `step()` é verificada pelos testes "
        "da seção 4.",
    "Funções auxiliares: executar, interpretar e exibir": "`executar_palavra` mede o tempo de "
        "`execute()`. `interpretar_resultado` explica a decisão lendo a fita final: sem marcador, a "
        "entrada era malformada; com `#Q`, a fórmula é insatisfatível. `resumo_execucao` e `exibir_fita` "
        "formatam a saída.",
}
escrever_modulo("src/maquina_turing.py", "SRC", EXPLICA_MT, "Cabeçalho e situações de execução")

md("## 3.2 Funções auxiliares: codificação e validação\n\n" + doc("etapa4_implementacao.md", "3. Funções auxiliares",
                                                                    preambulo=True))
EXPLICA_COD = {
    "Representação das fórmulas": "Representação de uma fórmula em Python e a expressão regular das "
        "palavras bem formadas. Estas funções montam entradas e explicam resultados; quem decide é a MT.",
    "Nomes de variáveis": "Nomes binários de variáveis, com largura fixa opcional, e conversão a partir "
        "do formato DIMACS (inteiros com sinal: `[[1, -2], [2, 3]]`).",
    "Codificar, decodificar e validar": "`codificar` produz $\\langle\\varphi\\rangle$, e `decodificar` faz "
        "o inverso. `validar_entrada` é o autômato de validação escrito em Python e informa o motivo de "
        "cada erro.",
    "Consultas e exibição": "Variáveis, avaliação sob uma atribuição, tamanho da palavra e exibição em "
        "notação lógica.",
}
escrever_modulo("src/codificacao.py", "SRC", EXPLICA_COD, "Representação das fórmulas")

md("## 3.3 Gerador de instâncias\n\n" + doc("etapa4_implementacao.md", "3.1 Famílias do gerador", nivel=3))
EXPLICA_GER = {
    "Famílias e a classe Instancia": "Lista das famílias e a classe `Instancia`, que guarda a palavra e "
        "seus metadados (família, n, m, k, semente e, quando conhecida, a satisfatibilidade por "
        "construção).",
    "Peças básicas": "Cláusula aleatória, núcleo contraditório ($x_1 \\rightsquigarrow \\neg x_1 "
        "\\rightsquigarrow x_1$) e o embaralhamento que esconde a estrutura sem mudar a "
        "satisfatibilidade.",
    "Famílias de instâncias": "Cinco geradores: aleatória, satisfatível (atribuição plantada), "
        "insatisfatível (núcleo + ruído) e as cadeias longas, satisfatível e insatisfatível.",
    "Interface pública: gerar_instancia e gerar_lote": "`gerar_instancia` usa um `random.Random(semente)` "
        "próprio: a mesma família, n, m e semente geram sempre a mesma palavra, com tamanho exato "
        "$m(2k+5)$.",
}
escrever_modulo("src/gerador_instancias.py", "SRC", EXPLICA_GER, "Famílias e a classe Instancia")

md("## 3.4 Demonstração do funcionamento\n\n" + doc("etapa4_implementacao.md", "4. Como usar")
   .split("No Python")[0].strip()
   + "\n\nNo notebook, basta importar os módulos gravados acima.")
code(r'''
# Importa o simulador, as funções auxiliares e o gerador gravados nas células anteriores.
from codificacao import codificar, formula_de_inteiros, formula_para_texto, validar_entrada
from gerador_instancias import FAMILIAS, gerar_instancia
from maquina_turing import MaquinaTuring, TuringMachine, executar_palavra, interpretar_resultado, resumo_execucao

print("MaquinaTuring é TuringMachine:", MaquinaTuring is TuringMachine)
''')
md("**Uso do template.** `TuringMachine(fita).execute()` devolve `(accept, steps, final_tape)`, como no "
   "enunciado.")
code(r'''
# (x1 ∨ ¬x2) ∧ (x2 ∨ x1), escrita no formato DIMACS e codificada como palavra sobre Σ.
w = codificar(formula_de_inteiros([[1, -2], [2, 1]]))
mt = TuringMachine(w)
accept, steps, final_tape = mt.execute()

print("fórmula   :", formula_para_texto(formula_de_inteiros([[1, -2], [2, 1]])))
print("palavra   :", w)
print("accept    :", accept)
print("steps     :", steps)
print("situação  :", mt.status)
print("fita final:", " ".join(final_tape))
''')
md("**Passo a passo.** Cada chamada de `step()` aplica uma transição. A configuração mostra o estado e a "
   "fita, com a célula sob a cabeça entre colchetes. Abaixo, os 12 primeiros passos para `(+1|-1)`: "
   "a fase de validação percorre a palavra para a direita.")
code(r'''
# Executa 12 passos, um de cada vez, mostrando a configuração após cada um.
mt = TuringMachine("(+1|-1)")
print(mt.configuracao())
for _ in range(12):
    continua = mt.step()
    print(mt.configuracao())
print("a máquina continua executando?", continua)
''')
md("**Diferentes tipos de entrada.** Uma fórmula satisfatível, uma insatisfatível (φ5 da seção 2.1), uma "
   "palavra malformada, uma com símbolo fora de $\\Sigma$ e a palavra vazia.")
code(r'''
# Executa a MT sobre entradas de cada tipo e mostra o resumo e a interpretação.
exemplos = [
    "(+1|-10)(+10|+1)",                                  # satisfatível
    "(+1|+10)(-1|+11)(-10|+11)(-11|+100)(-100|-11)",     # φ5: insatisfatível
    "(+1|-10",                                           # malformada (cláusula não fechada)
    "(+2|-1)",                                           # símbolo '2' fora de Σ
    "",                                                  # palavra vazia
]
for palavra in exemplos:
    print(resumo_execucao(executar_palavra(palavra)))
    print("-" * 80)
''')
md("**Limite de passos e laços.** Com um limite pequeno, a execução é interrompida e o resultado fica "
   "indeterminado. Chamar `execute()` de novo com um limite maior continua de onde parou.")
code(r'''
# Interrompe a execução em 100 passos e depois a retoma.
mt = TuringMachine("(+1|+1)(-1|-1)")
print("com limite 100  :", mt.execute(step_limit=100)[:2], mt.status)
print("continuando     :", mt.execute(step_limit=300000)[:2], mt.status)
''')
md("**Gerador de instâncias.** Uma instância de cada família, com n = 4 variáveis e m = 6 cláusulas: "
   "todas têm $|w| = 6 \\cdot (2 \\cdot 2 + 5) = 54$ símbolos.")
code(r'''
# Uma instância de cada família, a resposta da MT e a satisfatibilidade por construção (quando conhecida).
for familia in FAMILIAS:
    inst = gerar_instancia(familia, n=4, m=6, semente=7)
    r = executar_palavra(inst.palavra)
    print(f"{familia:15s} |w|={inst.tamanho}  MT: {r.status:8s} construção: {inst.satisfativel_por_construcao}")
    print("   ", formula_para_texto(list(inst.formula)))
''')

# ---------------------------------------------------------------- 4. Testes
md("# 4. TESTES\n\n" + doc("etapa5_testes.md", "1. Estratégia de validação"))
md("## 4.1 Algoritmo de referência\n\nOs algoritmos convencionais abaixo servem **somente** para conferir "
   "as respostas da MT; eles não participam da decisão.")
EXPLICA_REF = {
    "Algoritmos convencionais de 2-SAT": "Importações e a explicação do papel deste módulo.",
    "Grafo de implicação e componentes fortemente conexas (Kosaraju)": "Grafo de implicação ($x_i \\mapsto "
        "2i$, $\\neg x_i \\mapsto 2i+1$; o complemento de um vértice $v$ é `v ^ 1`) e componentes "
        "fortemente conexas por Kosaraju–Sharir, sem recursão.",
    "Decisão por SCC e por força bruta": "A fórmula é insatisfatível se e somente se algum $x$ e $\\neg x$ "
        "estão na mesma componente. A força bruta testa as $2^n$ atribuições em fórmulas pequenas.",
    "Comparação independente com a MT": "`comparar_com_mt` executa a MT e compara a resposta, palavra a "
        "palavra, com a SCC e com a força bruta.",
}
escrever_modulo("src/algoritmo_referencia.py", "SRC", EXPLICA_REF, "Algoritmos convencionais de 2-SAT")

md("## 4.2 Testes automatizados\n\nOs testes usam `unittest`, da biblioteca padrão. O arquivo é gravado em "
   "`tests/` e pode ser executado também no terminal com `python -m unittest discover -s tests -v`.")
EXPLICA_TESTES = {
    "Cabeçalho": "Importações e organização do arquivo de testes.",
    "Tabela de casos de teste": "Cada caso traz entrada, resultado esperado, situação final esperada e "
        "justificativa. A mesma tabela é usada nos testes e no relatório da seção 4.3.",
    "Testes dos casos de aceitação, rejeição e entradas inválidas": "Executa os casos por categoria e "
        "confere que a tabela é coerente com as referências independentes.",
    "Testes da definição formal": "Propriedades da 7-upla. Os dois testes que comparam a máquina com "
        "arquivos de `docs/` são pulados quando a documentação não está disponível, como no Colab.",
    "Testes do simulador": "Template, contagem de passos, equivalência entre `step` e `execute`, custo da "
        "fase 1, expansão da fita (com duas máquinas de brinquedo), limite de passos com laço infinito, "
        "determinismo e histórico.",
    "Testes da codificação e do gerador": "Ida e volta da codificação, validador × expressão regular, "
        "reprodutibilidade e rótulos de construção do gerador.",
    "Testes contra os algoritmos de referência": "SCC × força bruta, e MT × referências em instâncias "
        "pequenas, em instâncias maiores e em palavras aleatórias sobre $\\Sigma$.",
}
escrever_modulo("tests/test_maquina_turing.py", "TESTES", EXPLICA_TESTES, "Cabeçalho")

md("**Executando os testes.** A célula abaixo roda todos os testes. Cada linha termina em `ok` quando o "
   "teste passa; o resumo final diz se **todos** passaram.")
code(r'''
# Executa todos os testes automatizados e mostra o resultado de cada um.
import unittest

if TESTES not in sys.path:
    sys.path.insert(0, TESTES)
suite = unittest.defaultTestLoader.discover(TESTES)
resultado_testes = unittest.TextTestRunner(verbosity=2).run(suite)
print()
print("RESULTADO:", "todos os testes passaram ✓" if resultado_testes.wasSuccessful() else "HÁ TESTES FALHANDO ✗")
''')

md("## 4.3 Casos de teste: entrada, esperado, obtido e justificativa\n\n"
   + doc("etapa5_testes.md", "3. Casos de teste"))
code(r'''
# Executa cada caso da tabela e mostra entrada, resultado esperado, resultado obtido e justificativa.
import test_maquina_turing as testes

casos = pd.DataFrame(
    testes.tabela_casos(),
    columns=["id", "categoria", "entrada", "fórmula", "esperado", "obtido", "situação", "passos", "ok",
             "justificativa", "interpretação"],
)
casos["entrada"] = casos["entrada"].replace("", "ε")
print(f"{casos['ok'].sum()} de {len(casos)} casos com o resultado esperado.")
casos[["id", "categoria", "entrada", "esperado", "obtido", "situação", "passos", "ok", "justificativa"]]
''')

md("## 4.4 Comparação com o algoritmo de referência\n\nPara cada família do gerador, 100 instâncias com "
   "1 a 12 variáveis e 2 a 16 cláusulas, e mais 500 palavras aleatórias sobre $\\Sigma$ (quase todas "
   "malformadas). A MT é executada em todas, e sua resposta é comparada com a SCC e, até 12 variáveis, "
   "com a força bruta.")
code(r'''
# Compara a MT com a referência (SCC e força bruta) em instâncias geradas e palavras aleatórias.
import random

from algoritmo_referencia import comparar_com_mt

rng = random.Random(2026)
linhas = []
for familia in FAMILIAS:
    palavras = [gerar_instancia(familia, rng.randint(1, 12), rng.randint(2, 16), rng.randrange(10**9)).palavra
                for _ in range(100)]
    r = comparar_com_mt(palavras)
    satisfativeis = sum(1 for x in r["linhas"] if x["referencia_scc"])
    linhas.append((familia, r["total"], satisfativeis, r["concordam"], r["divergem"], r["interrompidas"]))
aleatorias = ["".join(rng.choice("()|+-01") for _ in range(rng.randint(0, 14))) for _ in range(500)]
r = comparar_com_mt(aleatorias)
linhas.append(("palavras aleatórias sobre Σ", r["total"], sum(1 for x in r["linhas"] if x["referencia_scc"]),
               r["concordam"], r["divergem"], r["interrompidas"]))
comparacao = pd.DataFrame(linhas, columns=["origem", "execuções", "satisfatíveis (ref.)", "concordam",
                                           "divergem", "interrompidas"])
print(f"Total: {comparacao['concordam'].sum()} de {comparacao['execuções'].sum()} execuções concordam com a referência.")
comparacao
''')

md("## 4.5 Teste de mutação\n\n" + doc("etapa5_testes.md", "5. Teste de mutação")
   + "\n\nA célula abaixo repete o teste de mutação: as 7 mutações, sobre os casos da seção 4.3 e 300 "
     "instâncias geradas.")
code(r'''
# Teste de mutação: altera uma transição de δ por vez e verifica se as respostas passam a divergir.
from algoritmo_referencia import decidir_referencia

mutacoes = [  # (descrição, (estado, símbolo), nova transição)
    ("fase 3 aceita em vez de rejeitar", ("f3_confere_d", "+f"), ("q_aceita", "+f", "R")),
    ("partida expandida tratada como não disparada", ("p_fim_le", "+e"), ("p_nao_condena", "+e", "L")),
    ("comparação trata bit 1 como igual a 0", ("c_compara_0", "1"), ("c_varre_0", "1*", "R")),
    ("candidata de nome mais longo não é descartada", ("c_confere_final", "0"), ("c_varre_final", "0", "R")),
    ("validação aceita cláusula com um só literal", ("v3", ")"), ("v7", ")", "R")),
    ("sobrevivente da comparação não é disparada", ("c_aplica", "-c"), ("c_aplica", "-", "L")),
    ("propagação ignora a parceira à esquerda", ("p_qual_literal", "|"), ("p_vai_barra", "|", "R")),
]
rng = random.Random(77)
palavras = [c.entrada for c in testes.CASOS if c.esperado != "ValueError"]
palavras += [gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 8), rng.randint(2, 10), s).palavra
             for s in range(300)]
esperado = {w: decidir_referencia(w) is True for w in palavras}

linhas = []
for descricao, chave, nova in mutacoes:
    delta_mutante = dict(definicao.DELTA)
    delta_mutante[chave] = nova

    class Mutante(TuringMachine):            # mesma máquina, com uma transição alterada
        delta = delta_mutante

    erradas = sum(Mutante(w).execute(10**6)[0] != esperado[w] for w in palavras)
    linhas.append((descricao, f"δ{chave}", f"{erradas} de {len(palavras)}", "sim" if erradas else "NÃO"))
pd.DataFrame(linhas, columns=["mutação", "transição alterada", "respostas erradas", "detectada?"])
''')
md("## 4.6 Limitações dos testes\n\n" + doc("etapa5_testes.md", "6. Limitações dos testes"))

# ---------------------------------------------------------------- 5. Análise de complexidade
md("# 5. ANÁLISE DE COMPLEXIDADE\n\n## 5.1 Objetivo e medidas\n\n" + doc("etapa6_experimentos.md", "1. Objetivo e medidas"))
md("## 5.2 Desenho experimental\n\n" + doc("etapa6_experimentos.md", "2. Desenho experimental"))
md("## 5.3 Código do experimento\n\nO módulo `experimentos.py` contém o gerador das séries, as funções de "
   "medição, a agregação, os ajustes de modelos e os gráficos.")
EXPLICA_EXP = {
    "Desenho experimental": "A docstring resume o desenho: séries, 30 tamanhos, 20 instâncias por tamanho "
        "e 10 execuções por instância, com a diferença entre instância e execução.",
    "Séries e tamanhos": "As três séries, os tamanhos ($m = n = 2 \\dots 31$), a semente de cada instância "
        "e o limite de passos derivado do custo teórico.",
    "Medição": "`medir_execucao` cronometra só o `execute()`. `executar_serie` gera as instâncias, obtém a "
        "resposta de referência e registra uma linha por execução: tamanho, n, m, passos, tempo, "
        "resultado e concordância. `executar_experimento` salva o CSV e o ambiente.",
    "Agregação": "`por_instancia` junta as 10 execuções de cada instância (passos, que devem ser iguais, e "
        "mediana do tempo). `resumo_por_tamanho` calcula média, desvio padrão e IC 95% por tamanho.",
    "Ajuste de modelos de crescimento": "Potência livre (regressão log-log, com IC do expoente), "
        "referências $cN$, $cN^2$ e $cN^3$ e exponencial, comparadas pelo erro relativo médio e pelo $R^2$.",
    "Teste do modelo de custo da Etapa 3": "`contar_trabalho` calcula, **sem executar a MT**, quantas "
        "chamadas da sub-rotina ela fará; `ajustar_modelo_custo` testa "
        "$T \\approx C(\\alpha k + \\beta)N + \\gamma \\cdot 2mN$; `expoente_local` mede a inclinação "
        "log-log em janelas de tamanhos.",
    "Gráficos": "Estilo comum (paleta de três cores validada para daltonismo, grade discreta) e as "
        "funções dos sete gráficos.",
}
escrever_modulo("src/experimentos.py", "SRC", EXPLICA_EXP, "Desenho experimental")

md(r"""
## 5.4 Obtenção dos dados

Escolha em `MODO` de onde vêm os dados:

| `MODO` | O que faz | Tempo aproximado |
|---|---|---|
| `"carregar"` (padrão) | usa o CSV do experimento completo, da pasta `resultados/` ou baixado de `URL_DADOS`; se não for possível obtê-lo, cai automaticamente para `"rapido"` | segundos |
| `"rapido"` | roda agora uma versão reduzida: 3 séries × 30 tamanhos × 4 instâncias × 1 execução. Serve para demonstração e **não** cumpre o mínimo de 20 instâncias e 10 execuções | poucos minutos |
| `"completo"` | roda agora o experimento inteiro: 18.000 execuções | cerca de 2 horas ou mais no Colab |

Os textos das seções 5 e 6 citam os valores do **experimento completo**, que é o resultado registrado
do trabalho.
""")
code(r'''
# Escolha da origem dos dados: "carregar", "rapido" ou "completo".
MODO = "carregar"
''')
code(r'''
# Obtém os dados conforme MODO e carrega-os num DataFrame (uma linha por execução).
import dataclasses
import urllib.request

import experimentos as ex

CSV_COMPLETO = os.path.join(RESULTADOS, "dados_experimentais.csv")


def obter_dados(modo):
    """Devolve (DataFrame, descrição da origem) segundo o modo escolhido."""
    if modo == "carregar":
        if not os.path.exists(CSV_COMPLETO):
            try:
                print("Baixando os dados do experimento completo de", URL_DADOS)
                urllib.request.urlretrieve(URL_DADOS, CSV_COMPLETO)
            except Exception as erro:
                print(f"Não foi possível obter o CSV ({erro}). Rodando a versão reduzida.")
                modo = "rapido"
        if modo == "carregar":
            return ex.carregar_dados(CSV_COMPLETO), "experimento completo (CSV registrado)"
    if modo == "rapido":
        series = [dataclasses.replace(s, instancias=4, execucoes=1) for s in ex.SERIES_PADRAO]
        pasta = os.path.join(RESULTADOS, "rapido")
    else:
        series, pasta = list(ex.SERIES_PADRAO), RESULTADOS
    ex.executar_experimento(series, pasta, progresso=print)
    return ex.carregar_dados(os.path.join(pasta, "dados_experimentais.csv")), f"execução '{modo}' neste ambiente"


df, origem_dos_dados = obter_dados(MODO)
print(f"Dados: {origem_dos_dados} — {len(df):,} execuções.".replace(",", "."))
df.head()
''')

md("## 5.5 Verificações da execução\n\nAntes de analisar, conferimos o determinismo, a concordância com a "
   "referência e as execuções interrompidas.")
code(r'''
# Agrega por instância e por tamanho e confere a execução.
resumo = ex.resumo_por_tamanho(df)
inst = ex.trabalho_por_instancia(ex.por_instancia(df))

print("execuções                 :", len(df))
print("instâncias distintas      :", len(inst))
print("tamanhos por série        :", resumo.groupby("serie", sort=False)["tamanho"].nunique().to_dict())
print("instâncias por tamanho    :", int(resumo["instancias"].min()), "| execuções por instância:",
      int(resumo["execucoes_por_instancia"].min()))
print("determinismo (grupos)     :", int(resumo["deterministico"].sum()), "de", len(resumo),
      "com o mesmo número de passos nas execuções repetidas")
print(f"concordância com SCC      : {100 * df['concorda'].mean():.2f}%")
print("execuções interrompidas   :", int(resumo["interrompidas"].sum()),
      f"| maior fração do limite usada: {100 * resumo['maior_fracao_do_limite'].max():.1f}%")
''')

md("## 5.6 Tabela de resultados por tamanho\n\nMédia, desvio padrão e intervalo de confiança de 95% dos "
   "passos; tempo médio (média das medianas de cada instância) e proporção de instâncias satisfatíveis.")
code(r'''
# Resumo por série e tamanho (os mesmos números do arquivo resultados/resumo_por_tamanho.csv).
def formatar(tabela, formatos):
    """Cópia da tabela com colunas numéricas convertidas em texto (milhar com ponto, decimal com vírgula)."""
    tabela = tabela.copy()
    for coluna, formato in formatos.items():
        tabela[coluna] = tabela[coluna].map(lambda v: formato.format(v).replace(",", "_").replace(".", ",")
                                            .replace("_", "."))
    return tabela


tabela = resumo[["serie", "tamanho", "m", "k", "passos_media", "passos_dp", "ic95_passos",
                 "passos_min", "passos_max", "tempo_media_s", "proporcao_sat"]].copy()
tabela.columns = ["série", "|w|", "n = m", "k", "passos (média)", "desvio padrão", "IC 95% (±)",
                  "mín.", "máx.", "tempo médio (s)", "fração SAT"]
inteiro = "{:,.0f}"
formatar(tabela, {"passos (média)": inteiro, "desvio padrão": inteiro, "IC 95% (±)": inteiro, "mín.": inteiro,
                  "máx.": inteiro, "tempo médio (s)": "{:.4f}", "fração SAT": "{:.0%}"})
''')

ETAPA6 = ler_doc("etapa6_experimentos.md")
GRAFICOS = [
    ("4.1 Passos", "5.7 Gráfico 1 — Passos × tamanho da entrada",
     "Média de passos por tamanho, com barras de erro iguais ao desvio padrão entre as 20 instâncias.",
     "fig = ex.grafico_passos(resumo)"),
    ("4.2 Comparação", "5.8 Gráfico 2 — Comparação com curvas de referência",
     "Crescimento observado contra as curvas $cN$, $cN^2$, $cN^3$ e exponencial, ajustadas aos dados, em "
     "escala linear (acima) e log-log (abaixo). Em seguida, a tabela de ajustes.",
     "fig = ex.grafico_comparacao(resumo)"),
    ("4.3 Tempo", "5.9 Gráficos 3 e 5 — Tempo de execução",
     "Tempo em segundos × tamanho (Gráfico 3) e tempo × número de passos (Gráfico 5).",
     "fig = ex.grafico_tempo(resumo)\nplt.show()\nfig = ex.grafico_tempo_por_passo(inst)"),
    ("4.4 Expoente", "5.10 Gráfico 4 — Expoente local",
     "Inclinação de $\\log T \\times \\log N$ em janelas de 7 tamanhos consecutivos.",
     "fig = ex.grafico_expoente_local(resumo)"),
    ("4.5 Instâncias", "5.11 Gráfico 6 — Satisfatíveis × insatisfatíveis",
     "Média de passos separando instâncias satisfatíveis e insatisfatíveis, em cada série.",
     "fig = ex.grafico_sat_unsat(inst)"),
    ("4.6 Teste", "5.12 Gráfico 7 — Teste do modelo de custo",
     "Passos medidos contra passos previstos pelo modelo de custo da Etapa 3, uma marca por instância. "
     "Em seguida, os coeficientes ajustados e o crescimento do trabalho em cada série.",
     "fig = ex.grafico_modelo_custo(inst)"),
]
md("Os gráficos a seguir usam um estilo comum, definido em `estilo_graficos()`.")
code(r'''
# Aplica o estilo comum dos gráficos (superfície clara, grade discreta, paleta validada).
import matplotlib.pyplot as plt

ex.estilo_graficos()
''')
for titulo_doc, titulo_nb, intro, chamada in GRAFICOS:
    md(f"## {titulo_nb}\n\n{intro}")
    code(f"# {titulo_nb.split(' — ')[0]}: gera o gráfico a partir dos dados agregados e o exibe.\n{chamada}\nplt.show()")
    if titulo_doc.startswith("4.2"):
        code(r'''
# Ajustes sobre a média de passos de cada série: expoente da potência livre (com IC 95%) e erro de cada modelo.
ajustes = ex.tabela_ajustes(resumo)
colunas = {"serie": "série", "expoente_b": "expoente b", "ic95_b_inf": "IC 95% inf.", "ic95_b_sup": "IC 95% sup.",
           "r2_potencia": "R² (log)", "mape_linear": "erro c·N", "mape_quadratico": "erro c·N²",
           "mape_cubico": "erro c·N³", "mape_exponencial": "erro a·e^(bN)", "mape_potencia": "erro a·N^b"}
ajustes = ajustes[list(colunas)].rename(columns=colunas)
formatos = {c: "{:.2f}" for c in ["expoente b", "IC 95% inf.", "IC 95% sup."]}
formatos["R² (log)"] = "{:.4f}"
formatos.update({c: "{:.0%}" for c in ajustes.columns if c.startswith("erro")})
formatar(ajustes, formatos)
''')
    if titulo_doc.startswith("4.6"):
        code(r'''
# Coeficientes do modelo de custo e crescimento do trabalho em cada série.
ajuste_custo = ex.ajustar_modelo_custo(inst)
print(f"α = {ajuste_custo['alfa']:.3f}   β = {ajuste_custo['beta']:.3f}   γ = {ajuste_custo['gama']:.3f}")
print(f"R² = {ajuste_custo['r2']:.6f}   erro relativo mediano = {100 * ajuste_custo['erro_relativo_mediano']:.2f}%"
      f"   maior erro = {100 * ajuste_custo['erro_relativo_max']:.2f}%")
faixa = (ex.expoente_aparente_do_modelo(resumo, ajuste_custo, lambda m: 0 * m),
         ex.expoente_aparente_do_modelo(resumo, ajuste_custo, lambda m: 2 * m))
print(f"faixa de expoentes do modelo nestes tamanhos: {faixa[0]:.2f} (E_s = 0) a {faixa[1]:.2f} (E_s = 2m)")
ex.mecanismo_por_serie(inst).round(3)
''')
    md("**Interpretação.** " + doc("etapa6_experimentos.md", titulo_doc, nivel=3))

md("## 5.13 Números de destaque\n\nValores citados na discussão, calculados a partir dos dados.")
code(r'''
# Números citados na discussão: proporção SAT da série aleatória, variação entre instâncias,
# razão de custo entre insatisfatíveis e satisfatíveis e relação entre tempo e passos.
import numpy as np

aleatoria = inst[inst["serie"] == "aleatoria"]
print(f"série aleatória: {aleatoria['satisfativel_ref'].mean():.0%} das instâncias são satisfatíveis")
for serie in dict.fromkeys(inst["serie"]):
    g = inst[inst["serie"] == serie]
    maior = g[g["tamanho"] == g["tamanho"].max()]
    sat, unsat = maior[maior["satisfativel_ref"]]["passos"], maior[~maior["satisfativel_ref"]]["passos"]
    texto = f"série {serie}, |w| = {g['tamanho'].max()}: coef. de variação = {maior['passos'].std() / maior['passos'].mean():.2f}"
    if len(sat) and len(unsat):
        texto += f"; insatisfatíveis / satisfatíveis = {unsat.mean() / sat.mean():.1f}×"
    print(texto)
inclinacao = np.polyfit(np.log(inst["passos"]), np.log(inst["tempo_mediana_s"]), 1)[0]
grandes = inst[inst["passos"] >= 100_000]
print(f"tempo × passos: inclinação log-log = {inclinacao:.3f}; "
      f"mediana de {1e9 * (grandes['tempo_mediana_s'] / grandes['passos']).median():.0f} ns por passo")
''')

# ---------------------------------------------------------------- 6. Discussão
md("# 6. DISCUSSÃO\n\n" + "Os valores citados referem-se ao experimento completo (seção 5).\n\n"
   + limpar(secao(ETAPA6, "5. Discussão"), subir=1))
md("## Tabela comparativa: complexidade teórica × resultado empírico\n\n" + doc("etapa6_experimentos.md", "6. Tabela comparativa"))
md("## Limitações do estudo\n\n" + doc("etapa6_experimentos.md", "7. Limitações do estudo"))
md(r"""
## Dificuldades encontradas

1. **Algoritmos de SCC não cabem numa fita.** Tarjan e Kosaraju dependem de pilha, recursão e acesso
   direto à memória. A solução foi decidir o **mesmo critério** (x e ¬x mutuamente alcançáveis) por
   marcação iterativa sobre a própria fórmula, com demonstração de correção (seções 2.5 e 2.6).
2. **Comparar nomes de variáveis distantes na fita.** A comparação ingênua, par a par, seria muito
   cara. A comparação em paralelo (um bit guardado no estado, uma varredura conferindo todas as
   candidatas) resolveu o problema com poucos estados.
3. **Sub-rotina sem pilha de chamadas.** O marcador `#P`/`#Q` no início da fita passou a servir também
   como endereço de retorno, o que evitou duplicar os 19 estados da sub-rotina.
4. **Tamanho da função de transição.** Com 734 transições, escrever $\delta$ à mão seria inviável e
   sujeito a erros. A solução foi construir $\delta$ por regras e gerar todas as tabelas do relatório
   a partir do código, com testes que falham se documentação e máquina divergirem.
5. **Template do enunciado.** A anotação `Dict[(str, str), (str, str, str)]` lança `TypeError` nas
   versões de Python usadas pelo Colab; foi corrigida para `Dict[Tuple[str, str], Tuple[str, str, str]]`.
6. **Tempo de simulação.** Instâncias com algumas centenas de símbolos exigem dezenas de milhões de
   passos. Um laço de execução otimizado (mesma $\delta$) e um piloto de calibração permitiram rodar as
   18.000 execuções em cerca de 1h40, mas esse tempo limitou a faixa de tamanhos.
7. **Expectativa não confirmada.** Esperava-se que fórmulas aleatórias com $m/n = 1$ misturassem
   casos satisfatíveis e insatisfatíveis, mas 98% foram satisfatíveis nesses tamanhos. A proporção
   equilibrada foi garantida, por construção, na série principal.
8. **Testes que poderiam passar por acaso.** O teste de mutação mostrou que os testes detectam erros
   reais e revelou que dois tipos de erro só são pegos por casos escritos à mão.
""")

# ---------------------------------------------------------------- 7. Conclusão
md(r"""
# 7. CONCLUSÃO

## Principais aprendizados

- **Decidir o mesmo critério não é executar o mesmo algoritmo.** A MT decide exatamente a condição do
  teorema de Aspvall, Plass e Tarjan, mas por um procedimento adequado a uma fita. Isso exigiu
  demonstrar que o procedimento é correto, em vez de apenas confiar no algoritmo conhecido.
- **Técnicas de programação de Máquinas de Turing** — armazenamento no estado, múltiplas trilhas,
  marcadores e sub-rotinas — tornam viável uma máquina com dezenas de estados que resolve um problema
  não trivial.
- **O modelo de computação tem custo.** Um problema linear numa máquina RAM passou a exigir tempo entre
  $N^{2}$ e $N^{3}$ numa MT de fita única, porque cada acesso à memória vira uma varredura da fita.
- **Análise empírica exige método:** distinguir instâncias de execuções, reportar a variação, estimar o
  expoente pelos dados, sem escolhê-lo antes, e testar o próprio modelo teórico contra a medição.

## Resultados alcançados

- Uma MT determinística de fita única, com 51 estados, 32 símbolos de fita e 734 transições, que
  **decide L2SAT**, com demonstração de correção e definição formal gerada a partir do próprio código.
- Implementação em Python fiel ao template, com fita infinita, contagem de passos, limite de passos e
  histórico.
- Validação com 33 testes automatizados, comparação com algoritmos independentes (100% de
  concordância) e teste de mutação (todas as mutações detectadas).
- Experimento com 18.000 execuções: crescimento polinomial entre $N^{2,25}$ e $N^{2,67}$, conforme o tipo
  de instância, explicado quase exatamente ($R^2 \approx 0{,}99999$) pelo modelo de custo da análise
  teórica.

## Limitações do estudo

Tamanhos limitados a 465 símbolos pelo tempo de simulação; razão $m/n$ fixa; pior caso construído, não
demonstrado; tempos medidos num único computador (detalhes na seção 6).

## Possíveis melhorias futuras

1. **Parada antecipada** e **testar cada literal uma só vez**, reduzindo o número de partidas, com nova
   demonstração de correção e nova medição.
2. **Versão com várias fitas**, comparando o custo medido com o da simulação em fita única.
3. **Simulador mais rápido** (por exemplo, em linguagem compilada) para medir tamanhos maiores e separar
   $N^3$ de $N^3/\log N$.
4. **Outras razões $m/n$** e outras famílias de instâncias, para mapear melhor a dependência do custo em
   relação à estrutura do grafo de implicação.
""")

# ---------------------------------------------------------------- 8. Referências
md("# 8. REFERÊNCIAS\n\n" + doc("etapa2_fundamentacao.md", "Referências") + "\n\n"
   + limpar(secao(ETAPA6, "Referências adicionais")).split("(As demais")[0].strip())


# ================================================================ gravação
def linhas_fonte(texto: str):
    partes_ = texto.split("\n")
    return [l + "\n" for l in partes_[:-1]] + [partes_[-1]]


def main() -> None:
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
