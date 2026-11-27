"""
algoritmo_referencia.py — Algoritmos convencionais de 2-SAT, usados SOMENTE para conferir a MT.

  * resolver_2sat:              grafo de implicação + componentes fortemente conexas
                                (Kosaraju–Sharir, versão iterativa), tempo O(n + m)
                                (Aspvall, Plass & Tarjan, 1979);
  * satisfativel_forca_bruta:   testa as 2^n atribuições (só para instâncias pequenas).

Estes algoritmos NÃO participam da decisão da Máquina de Turing. Eles existem para
que os testes e experimentos possam verificar, de forma independente, se a MT
aceita exatamente as fórmulas satisfatíveis.
"""

import itertools
from typing import Dict, List, Optional, Sequence, Tuple

from codificacao import Formula, avaliar, decodificar, validar_entrada, variaveis
# %% Grafo de implicação e componentes fortemente conexas (Kosaraju)


# ------------------------------------------------------------------ grafo de implicação
def grafo_implicacao(formula: Formula) -> Tuple[List[str], List[List[int]]]:
    """
    Grafo de implicação: o literal x_i é o vértice 2i e ¬x_i é o vértice 2i + 1
    (o complemento de um vértice v é v ^ 1). Cada cláusula (a ∨ b) gera ¬a → b e ¬b → a.
    """
    nomes = variaveis(formula)
    indice = {nome: i for i, nome in enumerate(nomes)}
    adj: List[List[int]] = [[] for _ in range(2 * len(nomes))]

    def vertice(lit) -> int:
        nome, positivo = lit
        return 2 * indice[nome] + (0 if positivo else 1)

    for a, b in formula:
        va, vb = vertice(a), vertice(b)
        adj[va ^ 1].append(vb)   # ¬a → b
        adj[vb ^ 1].append(va)   # ¬b → a
    return nomes, adj


def kosaraju(adj: Sequence[Sequence[int]]) -> List[int]:
    """
    Componentes fortemente conexas (Kosaraju–Sharir), sem recursão.
    Retorna comp[v]; os identificadores seguem a ordem topológica do grafo de componentes.
    """
    n = len(adj)
    reverso: List[List[int]] = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            reverso[v].append(u)

    # 1ª passada: busca em profundidade em G, registrando a ordem de término.
    visitado = [False] * n
    ordem: List[int] = []
    for s in range(n):
        if visitado[s]:
            continue
        visitado[s] = True
        pilha = [(s, 0)]
        while pilha:
            u, i = pilha[-1]
            if i < len(adj[u]):
                pilha[-1] = (u, i + 1)
                v = adj[u][i]
                if not visitado[v]:
                    visitado[v] = True
                    pilha.append((v, 0))
            else:
                pilha.pop()
                ordem.append(u)

    # 2ª passada: busca no grafo transposto, em ordem decrescente de término.
    comp = [-1] * n
    c = 0
    for s in reversed(ordem):
        if comp[s] != -1:
            continue
        comp[s] = c
        pilha2 = [s]
        while pilha2:
            u = pilha2.pop()
            for v in reverso[u]:
                if comp[v] == -1:
                    comp[v] = c
                    pilha2.append(v)
        c += 1
    return comp
# %% Decisão por SCC e por força bruta


def resolver_2sat(formula: Formula) -> Tuple[bool, Optional[Dict[str, bool]]]:
    """
    Decide a satisfatibilidade por SCC. Se satisfatível, devolve também uma atribuição:
    x_i é verdadeira quando a componente de x_i vem depois da de ¬x_i na ordem topológica.
    """
    nomes, adj = grafo_implicacao(formula)
    comp = kosaraju(adj)
    for i in range(len(nomes)):
        if comp[2 * i] == comp[2 * i + 1]:
            return False, None
    return True, {nome: comp[2 * i] > comp[2 * i + 1] for i, nome in enumerate(nomes)}


def satisfativel_forca_bruta(formula: Formula, max_variaveis: int = 20) -> bool:
    """Testa todas as atribuições. Recusa fórmulas com mais de `max_variaveis` variáveis."""
    nomes = variaveis(formula)
    if len(nomes) > max_variaveis:
        raise ValueError(f"Força bruta limitada a {max_variaveis} variáveis (a fórmula tem {len(nomes)}).")
    for valores in itertools.product((False, True), repeat=len(nomes)):
        if avaliar(formula, dict(zip(nomes, valores))):
            return True
    return False


def decidir_referencia(palavra: str) -> Optional[bool]:
    """Resposta de referência para uma palavra: None se malformada; senão, se é satisfatível."""
    if not validar_entrada(palavra)[0]:
        return None
    return resolver_2sat(decodificar(palavra))[0]


def pertence_l2sat_referencia(palavra: str) -> bool:
    """w ∈ L2SAT segundo a referência (malformadas não pertencem)."""
    return decidir_referencia(palavra) is True
# %% Comparação independente com a MT


# ------------------------------------------------------------------ comparação com a MT
def comparar_com_mt(palavras: Sequence[str], step_limit: int = 10**9,
                    forca_bruta_ate: int = 12) -> Dict[str, object]:
    """
    Executa a MT sobre cada palavra e compara com a referência por SCC (e com a força
    bruta, quando a fórmula tem até `forca_bruta_ate` variáveis).

    Retorna um dicionário com 'linhas' (uma por palavra) e os totais
    'total', 'concordam', 'divergem', 'interrompidas'.
    """
    from maquina_turing import INTERROMPIDA, executar_palavra   # importação local: a MT é o objeto testado

    linhas = []
    for w in palavras:
        r = executar_palavra(w, step_limit)
        ref = decidir_referencia(w)
        bruta = None
        if ref is not None:
            formula = decodificar(w)
            if len(variaveis(formula)) <= forca_bruta_ate:
                bruta = satisfativel_forca_bruta(formula)
        esperado = ref is True
        concorda = r.status != INTERROMPIDA and r.aceita == esperado and (bruta is None or bruta == esperado)
        linhas.append({"palavra": w, "tamanho": r.tamanho, "status_mt": r.status, "mt_aceita": r.aceita,
                       "passos": r.passos, "referencia_scc": ref, "forca_bruta": bruta, "concorda": concorda})
    interrompidas = sum(1 for x in linhas if x["status_mt"] == INTERROMPIDA)
    concordam = sum(1 for x in linhas if x["concorda"])
    return {"linhas": linhas, "total": len(linhas), "concordam": concordam,
            "divergem": len(linhas) - concordam - interrompidas, "interrompidas": interrompidas}
