"""
codificacao.py — Codificação ⟨φ⟩ de fórmulas 2-FNC como palavras sobre Σ (Etapa 2, Seção 3).

Representação de uma fórmula em Python:
    Literal  = (nome, positivo)       por exemplo ('10', False) é ¬x_10
    Clausula = (Literal, Literal)
    Formula  = lista de Clausula

Codificação:  ⟨x_u⟩ = '+u',  ⟨¬x_u⟩ = '-u',  ⟨(a ∨ b)⟩ = '(' ⟨a⟩ '|' ⟨b⟩ ')',
              ⟨C1 ∧ … ∧ Cm⟩ = ⟨C1⟩…⟨Cm⟩   (m ≥ 1).

IMPORTANTE: as funções deste módulo são utilitários para montar entradas, testes e
relatórios. A decisão de pertinência a L2SAT é feita exclusivamente pela Máquina
de Turing (maquina_turing.py), que tem sua própria fase de validação.
"""

import re
from typing import Dict, List, Optional, Sequence, Tuple

Literal = Tuple[str, bool]
Clausula = Tuple[Literal, Literal]
Formula = List[Clausula]

SIGMA = frozenset("()|+-01")

# Linguagem regular das palavras bem formadas (Etapa 2, Seção 3.4)
PADRAO_BEM_FORMADA = re.compile(r"(\([+-][01]+\|[+-][01]+\))+")
_PADRAO_CLAUSULA = re.compile(r"\(([+-])([01]+)\|([+-])([01]+)\)")
# %% Nomes de variáveis


# ----------------------------------------------------------------- nomes de variáveis
def largura_nomes(n: int) -> int:
    """Número de bits para dar nomes distintos de mesma largura a n variáveis (0 … n−1)."""
    if n < 1:
        raise ValueError("É preciso ao menos uma variável.")
    return max(1, (n - 1).bit_length())


def nome_binario(indice: int, largura: Optional[int] = None) -> str:
    """Nome binário de uma variável; com `largura`, completa com zeros à esquerda."""
    if indice < 0:
        raise ValueError("O índice da variável deve ser não negativo.")
    nome = format(indice, "b")
    if largura is not None:
        if len(nome) > largura:
            raise ValueError(f"O índice {indice} não cabe em {largura} bits.")
        nome = nome.zfill(largura)
    return nome


def formula_de_inteiros(clausulas: Sequence[Sequence[int]], largura: Optional[int] = None) -> Formula:
    """
    Converte cláusulas no estilo DIMACS (inteiros não nulos; negativo = negação) em Formula.
    A variável x_i recebe o nome binário de i. Exemplo: [[1, -2], [2, 3]] → (x1 ∨ ¬x2) ∧ (x2 ∨ x3).
    """
    formula: Formula = []
    for c in clausulas:
        if len(c) != 2:
            raise ValueError(f"Cláusula {list(c)} não tem exatamente dois literais.")
        lits = []
        for v in c:
            if v == 0:
                raise ValueError("O literal 0 não é permitido (use inteiros não nulos).")
            lits.append((nome_binario(abs(v), largura), v > 0))
        formula.append((lits[0], lits[1]))
    return formula
# %% Codificar, decodificar e validar


# ----------------------------------------------------------------- codificar / decodificar
def codificar_literal(lit: Literal) -> str:
    nome, positivo = lit
    if not nome or set(nome) - {"0", "1"}:
        raise ValueError(f"Nome de variável inválido: {nome!r} (deve ser binário e não vazio).")
    return ("+" if positivo else "-") + nome


def codificar(formula: Formula) -> str:
    """⟨φ⟩: palavra sobre Σ que codifica a fórmula (exige ao menos uma cláusula)."""
    if not formula:
        raise ValueError("A codificação exige ao menos uma cláusula (m ≥ 1).")
    return "".join(f"({codificar_literal(a)}|{codificar_literal(b)})" for a, b in formula)


def eh_bem_formada(palavra: str) -> bool:
    """True se a palavra pertence a WF (linguagem regular das codificações)."""
    return PADRAO_BEM_FORMADA.fullmatch(palavra) is not None


def decodificar(palavra: str) -> Formula:
    """Fórmula codificada pela palavra; lança ValueError (com o motivo) se ela for malformada."""
    ok, motivo = validar_entrada(palavra)
    if not ok:
        raise ValueError(motivo)
    return [((n1, s1 == "+"), (n2, s2 == "+")) for s1, n1, s2, n2 in _PADRAO_CLAUSULA.findall(palavra)]


_ESPERADO = {
    0: "'(' no início de uma cláusula",
    1: "o sinal ('+' ou '-') do 1º literal",
    2: "o primeiro bit do nome do 1º literal",
    3: "um bit ou '|' depois do nome do 1º literal",
    4: "o sinal ('+' ou '-') do 2º literal",
    5: "o primeiro bit do nome do 2º literal",
    6: "um bit ou ')' depois do nome do 2º literal",
    7: "'(' de uma nova cláusula ou o fim da palavra",
}
_TRANSICOES = {
    (0, "("): 1, (1, "+"): 2, (1, "-"): 2, (2, "0"): 3, (2, "1"): 3, (3, "0"): 3, (3, "1"): 3,
    (3, "|"): 4, (4, "+"): 5, (4, "-"): 5, (5, "0"): 6, (5, "1"): 6, (6, "0"): 6, (6, "1"): 6,
    (6, ")"): 7, (7, "("): 1,
}


def validar_entrada(palavra: str) -> Tuple[bool, str]:
    """
    Validador independente (o mesmo autômato da Etapa 2, Seção 3.5, escrito em Python).
    Retorna (bem_formada, explicação).
    """
    if palavra == "":
        return False, "palavra vazia: a codificação exige ao menos uma cláusula"
    estado = 0
    for i, x in enumerate(palavra):
        if x not in SIGMA:
            return False, f"símbolo {x!r} fora de Σ na posição {i}"
        prox = _TRANSICOES.get((estado, x))
        if prox is None:
            return False, f"posição {i}: lido {x!r}, mas era esperado {_ESPERADO[estado]}"
        estado = prox
    if estado != 7:
        return False, f"a palavra terminou no meio de uma cláusula (era esperado {_ESPERADO[estado]})"
    return True, "bem formada"
# %% Consultas e exibição


# ----------------------------------------------------------------- consultas e exibição
def variaveis(formula: Formula) -> List[str]:
    """Nomes das variáveis da fórmula, em ordem de primeira ocorrência."""
    vistos: Dict[str, None] = {}
    for clausula in formula:
        for nome, _ in clausula:
            vistos.setdefault(nome, None)
    return list(vistos)


def avaliar(formula: Formula, atribuicao: Dict[str, bool]) -> bool:
    """Valor da fórmula sob uma atribuição {nome: valor}."""
    return all(any(atribuicao[nome] == positivo for nome, positivo in c) for c in formula)


def tamanho_palavra(m: int, k: int) -> int:
    """|⟨φ⟩| para m cláusulas cujos nomes têm todos k bits: m(2k + 5)."""
    return m * (2 * k + 5)


def formula_para_texto(formula: Formula) -> str:
    """
    Fórmula em notação lógica, por exemplo '(x1 ∨ ¬x2) ∧ (x2 ∨ x3)'.
    Usa o valor numérico do nome quando isso não gera ambiguidade (nomes de mesma largura
    ou sem zeros à esquerda); caso contrário, mostra o nome binário: x[01].
    """
    nomes = variaveis(formula)
    numericos = {int(n, 2) for n in nomes}
    mesma_largura = len({len(n) for n in nomes}) == 1
    sem_zero_esquerda = all(n == "0" or not n.startswith("0") for n in nomes)
    usar_numero = len(numericos) == len(nomes) and (mesma_largura or sem_zero_esquerda)

    def lit(nome: str, positivo: bool) -> str:
        v = f"x{int(nome, 2)}" if usar_numero else f"x[{nome}]"
        return v if positivo else "¬" + v

    return " ∧ ".join(f"({lit(*a)} ∨ {lit(*b)})" for a, b in formula)
