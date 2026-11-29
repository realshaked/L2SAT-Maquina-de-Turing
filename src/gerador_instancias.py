"""
gerador_instancias.py — Geração reprodutível de instâncias de 2-SAT.

As variáveis são as letras a–z (no máximo n = 26). Cada literal negado custa um símbolo
'-' a mais, então o tamanho da palavra é

    |w| = 5m + t,    t = número de literais negados.

Para que todas as instâncias de um mesmo par (n, m) tenham exatamente o mesmo tamanho de
palavra (o enunciado pede "tamanhos de palavra"), o gerador aceita o parâmetro `negativos`:
ele repete a geração, com a mesma sequência pseudoaleatória, até a fórmula ter exatamente
t = `negativos` literais negados. Como a fórmula já sai com cerca de metade de literais
negados, bastam poucas tentativas.

Famílias:
  * "aleatoria"      — cláusulas uniformes; a satisfatibilidade não é conhecida de
                       antemão (perto de m/n ≈ 1 há mistura de casos SAT e UNSAT);
  * "satisfativel"   — satisfatível por construção (atribuição plantada);
  * "insatisfativel" — insatisfatível por construção (núcleo x ⇝ ¬x ⇝ x + ruído);
  * "cadeia_sat"     — anel de implicações x1 → x2 → … → x1 (satisfatível), que força
                       propagações longas em todas as partidas;
  * "cadeia_insat"   — núcleo contraditório cobrindo todas as variáveis disponíveis.

Reprodutibilidade: cada instância é gerada por um random.Random(semente) próprio;
a mesma (família, n, m, semente, negativos) produz sempre a mesma palavra.
"""

import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

from codificacao import LETRAS, Formula, codificar, letra, tamanho_palavra

# Literal no nível de índices: (índice da variável 0 … n−1, positivo?)
_Lit = Tuple[int, bool]
_Cl = Tuple[_Lit, _Lit]

FAMILIAS = ("aleatoria", "satisfativel", "insatisfativel", "cadeia_sat", "cadeia_insat")
MAX_VARIAVEIS = len(LETRAS)
MAX_TENTATIVAS = 100_000


@dataclass(frozen=True)
class Instancia:
    """Uma instância gerada: a palavra ⟨φ⟩ e seus metadados."""
    palavra: str
    formula: Tuple[Tuple[Tuple[str, bool], Tuple[str, bool]], ...]
    familia: str
    n: int                                  # número de variáveis disponíveis (letras a, b, …)
    m: int                                  # número de cláusulas
    negativos: int                          # literais negados, isto é, símbolos '-' na palavra
    semente: int
    satisfativel_por_construcao: Optional[bool]   # None quando não é conhecido de antemão

    @property
    def tamanho(self) -> int:
        """|w|, em símbolos."""
        return len(self.palavra)
# %% Peças básicas


# ------------------------------------------------------------------ peças básicas
def _clausula_aleatoria(rng: random.Random, n: int) -> _Cl:
    """Dois literais de variáveis distintas (se n ≥ 2), com sinais uniformes."""
    if n >= 2:
        i, j = rng.sample(range(n), 2)
    else:
        i = j = 0
    return (i, rng.random() < 0.5), (j, rng.random() < 0.5)


def _nucleo_contraditorio(variaveis: List[int]) -> List[_Cl]:
    """
    Cláusulas que tornam a fórmula insatisfatível usando as L variáveis dadas (L ≥ 1):
      cadeia A:  x1 → x2 → … → xr → ¬x1
      cadeia B:  ¬x1 → y1 → … → ys → x1      (r + s = L)
    Assim, x1 ⇝ ¬x1 e ¬x1 ⇝ x1. São L + 1 cláusulas.
    """
    L = len(variaveis)
    r = (L + 1) // 2
    xs, ys = variaveis[:r], variaveis[r:]
    cl: List[_Cl] = []
    for a, b in zip(xs, xs[1:]):                  # xi → x(i+1)  ≡  (¬xi ∨ x(i+1))
        cl.append(((a, False), (b, True)))
    cl.append(((xs[-1], False), (xs[0], False)))  # xr → ¬x1    ≡  (¬xr ∨ ¬x1)
    if ys:
        cl.append(((xs[0], True), (ys[0], True)))         # ¬x1 → y1  ≡  (x1 ∨ y1)
        for a, b in zip(ys, ys[1:]):
            cl.append(((a, False), (b, True)))            # yj → y(j+1)
        cl.append(((ys[-1], False), (xs[0], True)))       # ys → x1   ≡  (¬ys ∨ x1)
    else:
        cl.append(((xs[0], True), (xs[0], True)))         # ¬x1 → x1  ≡  (x1 ∨ x1)
    return cl


def _embaralhar(rng: random.Random, clausulas: List[_Cl], n: int) -> List[_Cl]:
    """
    Esconde a estrutura construída sem alterar a satisfatibilidade: renomeia as variáveis
    (permutação), inverte a polaridade de cada variável com probabilidade 1/2, embaralha a
    ordem das cláusulas e a ordem dos literais dentro de cada cláusula.
    """
    perm = list(range(n))
    rng.shuffle(perm)
    inverte = [rng.random() < 0.5 for _ in range(n)]
    novas = []
    for clausula in clausulas:
        lits = [(perm[i], s != inverte[i]) for i, s in clausula]
        rng.shuffle(lits)
        novas.append((lits[0], lits[1]))
    rng.shuffle(novas)
    return novas
# %% Famílias de instâncias


# ------------------------------------------------------------------ famílias
def _aleatoria(rng, n, m):
    return [_clausula_aleatoria(rng, n) for _ in range(m)], None


def _satisfativel(rng, n, m):
    alfa = [rng.random() < 0.5 for _ in range(n)]          # atribuição plantada
    clausulas = []
    for _ in range(m):
        (i, si), (j, sj) = _clausula_aleatoria(rng, n)
        if alfa[i] != si and alfa[j] != sj:                 # ambos falsos sob α: corrige um sinal
            if rng.random() < 0.5:
                si = not si
            else:
                sj = not sj
        clausulas.append(((i, si), (j, sj)))
    return clausulas, True


def _insatisfativel(rng, n, m, comprimento: Optional[int] = None):
    if m < 2:
        raise ValueError("Uma fórmula 2-FNC insatisfatível precisa de ao menos 2 cláusulas.")
    maximo = min(n, m - 1)
    L = comprimento if comprimento is not None else rng.randint(1, maximo)
    nucleo = _nucleo_contraditorio(list(range(L)))
    ruido = [_clausula_aleatoria(rng, n) for _ in range(m - len(nucleo))]
    return _embaralhar(rng, nucleo + ruido, n), False


def _cadeia_sat(rng, n, m):
    L = min(n, m)
    anel = [((i, False), ((i + 1) % L, True)) for i in range(L)] if L >= 2 else [((0, True), (0, True))]
    # Ruído compatível com a atribuição "todas verdadeiras", que satisfaz o anel.
    ruido = []
    for _ in range(m - len(anel)):
        (i, si), (j, sj) = _clausula_aleatoria(rng, n)
        if not si and not sj:
            si = True
        ruido.append(((i, si), (j, sj)))
    return _embaralhar(rng, anel + ruido, n), True


def _cadeia_insat(rng, n, m):
    if m < 2:
        raise ValueError("Uma fórmula 2-FNC insatisfatível precisa de ao menos 2 cláusulas.")
    return _insatisfativel(rng, n, m, comprimento=min(n, m - 1))
# %% Interface pública: gerar_instancia e gerar_lote


_GERADORES = {
    "aleatoria": _aleatoria,
    "satisfativel": _satisfativel,
    "insatisfativel": _insatisfativel,
    "cadeia_sat": _cadeia_sat,
    "cadeia_insat": _cadeia_insat,
}


def _contar_negativos(clausulas: List[_Cl]) -> int:
    return sum(1 for c in clausulas for _, positivo in c if not positivo)


def gerar_instancia(familia: str, n: int, m: int, semente: int, negativos: Optional[int] = None) -> Instancia:
    """
    Gera uma instância da família com n variáveis disponíveis (n ≤ 26) e m cláusulas.
    O mesmo (familia, n, m, semente, negativos) gera sempre a mesma instância.
    Com `negativos`, a fórmula tem exatamente essa quantidade de literais negados, e então
    |w| = 5m + negativos (0 ≤ negativos ≤ 2m).
    """
    if familia not in _GERADORES:
        raise ValueError(f"Família desconhecida: {familia!r}. Opções: {', '.join(FAMILIAS)}")
    if n < 1 or m < 1:
        raise ValueError("São necessários n ≥ 1 e m ≥ 1.")
    if n > MAX_VARIAVEIS:
        raise ValueError(f"Há apenas {MAX_VARIAVEIS} letras (a–z): n deve ser no máximo {MAX_VARIAVEIS}.")
    if negativos is not None and not 0 <= negativos <= 2 * m:
        raise ValueError(f"negativos deve estar entre 0 e 2m = {2 * m}.")
    rng = random.Random(semente)
    for _ in range(MAX_TENTATIVAS):
        clausulas, sat = _GERADORES[familia](rng, n, m)
        if negativos is None or _contar_negativos(clausulas) == negativos:
            break
    else:
        raise ValueError(f"Não foi possível gerar {familia} com n = {n}, m = {m} e {negativos} literais negados.")
    formula: Formula = [((letra(i), si), (letra(j), sj)) for (i, si), (j, sj) in clausulas]
    palavra = codificar(formula)
    t = _contar_negativos(clausulas)
    assert len(palavra) == tamanho_palavra(m, t)
    return Instancia(palavra, tuple(formula), familia, n, m, t, semente, sat)


def gerar_lote(familia: str, n: int, m: int, quantidade: int, semente_base: int = 0,
               negativos: Optional[int] = None) -> List[Instancia]:
    """`quantidade` instâncias independentes, com sementes semente_base, semente_base+1, …"""
    return [gerar_instancia(familia, n, m, semente_base + i, negativos) for i in range(quantidade)]
