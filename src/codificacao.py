"""
codificacao.py — Codificação ⟨φ⟩ de fórmulas 2-FNC como palavras sobre Σ (Etapa 2, Seção 3).

Representação de uma fórmula em Python:
    Literal  = (variável, positivo)   por exemplo ('b', False) é ¬b
    Clausula = (Literal, Literal)
    Formula  = lista de Clausula

Codificação (as variáveis são as letras minúsculas a–z; a negação é o prefixo '-'):
    ⟨x⟩ = x,  ⟨¬x⟩ = -x,  ⟨(l1 ∨ l2)⟩ = '(' ⟨l1⟩ '|' ⟨l2⟩ ')',
    ⟨C1 ∧ … ∧ Cm⟩ = ⟨C1⟩…⟨Cm⟩   (m ≥ 1).

IMPORTANTE: as funções deste módulo são utilitários para montar entradas, testes e
relatórios. A decisão de pertinência a L2SAT é feita exclusivamente pela Máquina
de Turing (maquina_turing.py), que tem sua própria fase de validação.
"""

import re
import string
from typing import Dict, List, Sequence, Tuple

Literal = Tuple[str, bool]
Clausula = Tuple[Literal, Literal]
Formula = List[Clausula]

LETRAS = string.ascii_lowercase                 # as 26 variáveis possíveis: a … z
SIGMA = frozenset("()|-" + LETRAS)

# Linguagem regular das palavras bem formadas (Etapa 2, Seção 3.4)
PADRAO_BEM_FORMADA = re.compile(r"(\(-?[a-z]\|-?[a-z]\))+")
_PADRAO_CLAUSULA = re.compile(r"\((-?)([a-z])\|(-?)([a-z])\)")
# %% Variáveis e conversão


# ----------------------------------------------------------------- variáveis
def letra(indice: int) -> str:
    """Letra da variável de índice 0 … 25 (0 → 'a', 25 → 'z')."""
    if not 0 <= indice < len(LETRAS):
        raise ValueError(f"O índice {indice} não corresponde a uma letra a–z (use 0 a {len(LETRAS) - 1}).")
    return LETRAS[indice]


def formula_de_inteiros(clausulas: Sequence[Sequence[int]]) -> Formula:
    """
    Converte cláusulas no estilo DIMACS (inteiros não nulos; negativo = negação) em Formula.
    A variável x_i (i = 1 … 26) é a i-ésima letra. Exemplo: [[1, -2], [2, 3]] → (a ∨ ¬b) ∧ (b ∨ c).
    """
    formula: Formula = []
    for c in clausulas:
        if len(c) != 2:
            raise ValueError(f"Cláusula {list(c)} não tem exatamente dois literais.")
        lits = []
        for v in c:
            if v == 0:
                raise ValueError("O literal 0 não é permitido (use inteiros não nulos).")
            lits.append((letra(abs(v) - 1), v > 0))
        formula.append((lits[0], lits[1]))
    return formula
# %% Codificar, decodificar e validar


# ----------------------------------------------------------------- codificar / decodificar
def codificar_literal(lit: Literal) -> str:
    nome, positivo = lit
    if len(nome) != 1 or nome not in LETRAS:
        raise ValueError(f"Variável inválida: {nome!r} (deve ser uma letra minúscula a–z).")
    return nome if positivo else "-" + nome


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
    return [((n1, s1 == ""), (n2, s2 == "")) for s1, n1, s2, n2 in _PADRAO_CLAUSULA.findall(palavra)]


_ESPERADO = {
    0: "'(' no início de uma cláusula",
    1: "o 1º literal ('-' ou uma letra a–z)",
    2: "a letra do 1º literal (depois do '-')",
    3: "'|' depois do 1º literal",
    4: "o 2º literal ('-' ou uma letra a–z)",
    5: "a letra do 2º literal (depois do '-')",
    6: "')' depois do 2º literal",
    7: "'(' de uma nova cláusula ou o fim da palavra",
}
_TRANSICOES = {(0, "("): 1, (1, "-"): 2, (3, "|"): 4, (4, "-"): 5, (6, ")"): 7, (7, "("): 1}
for _x in LETRAS:
    _TRANSICOES[(1, _x)] = 3
    _TRANSICOES[(2, _x)] = 3
    _TRANSICOES[(4, _x)] = 6
    _TRANSICOES[(5, _x)] = 6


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
    """Variáveis da fórmula, em ordem de primeira ocorrência."""
    vistos: Dict[str, None] = {}
    for clausula in formula:
        for nome, _ in clausula:
            vistos.setdefault(nome, None)
    return list(vistos)


def avaliar(formula: Formula, atribuicao: Dict[str, bool]) -> bool:
    """Valor da fórmula sob uma atribuição {variável: valor}."""
    return all(any(atribuicao[nome] == positivo for nome, positivo in c) for c in formula)


def contar_negativos(formula: Formula) -> int:
    """Número de literais negados (cada um custa um símbolo '-' a mais na palavra)."""
    return sum(1 for c in formula for _, positivo in c if not positivo)


def tamanho_palavra(m: int, negativos: int) -> int:
    """|⟨φ⟩| para m cláusulas com `negativos` literais negados: 6m + negativos."""
    return 5 * m + negativos


def formula_para_texto(formula: Formula) -> str:
    """Fórmula em notação lógica, por exemplo '(a ∨ ¬b) ∧ (b ∨ c)'."""
    def lit(nome: str, positivo: bool) -> str:
        return nome if positivo else "¬" + nome

    return " ∧ ".join(f"({lit(*a)} ∨ {lit(*b)})" for a, b in formula)
