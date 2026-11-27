"""
Executa os testes e regenera as tabelas de docs/etapa5_testes.md (trechos entre
<!-- GERADO:nome --> e <!-- /GERADO:nome -->) com os resultados OBTIDOS nesta execução.

Uso (na raiz do projeto):  python scripts/gerar_relatorio_testes.py
"""
import io
import os
import platform
import random
import re
import sys
import time
import unittest
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "tests"))

import delta_l2sat as definicao  # noqa: E402
from algoritmo_referencia import comparar_com_mt, decidir_referencia  # noqa: E402
from gerador_instancias import FAMILIAS, gerar_instancia  # noqa: E402
from maquina_turing import TuringMachine  # noqa: E402
import test_maquina_turing as testes  # noqa: E402

DOC = os.path.join(RAIZ, "docs", "etapa5_testes.md")


def md(x: str) -> str:
    return "`" + x.replace("|", "\\|") + "`" if x else "ε"


def texto(x: str) -> str:
    return str(x).replace("|", "\\|")


# ---------------------------------------------------------------- 1. suíte unittest
def rodar_suite() -> str:
    suite = unittest.TestLoader().discover(os.path.join(RAIZ, "tests"))
    saida = io.StringIO()
    inicio = time.perf_counter()
    resultado = unittest.TextTestRunner(stream=saida, verbosity=2).run(suite)
    duracao = time.perf_counter() - inicio
    por_classe = Counter()
    for linha in saida.getvalue().splitlines():
        m = re.match(r"\S+ \(test_maquina_turing\.(\w+)\.\w+\)", linha)
        if m:
            por_classe[m.group(1)] += 1
    ok = resultado.wasSuccessful()
    linhas = [f"**{resultado.testsRun} testes executados em {duracao:.1f} s — "
              f"{'todos passaram (OK)' if ok else 'HÁ FALHAS'}.** "
              f"Falhas: {len(resultado.failures)}; erros: {len(resultado.errors)}. "
              f"Python {platform.python_version()}.", "",
              "| Grupo de testes | Quantidade |", "|---|---|"]
    linhas += [f"| `{c}` | {q} |" for c, q in sorted(por_classe.items())]
    return "\n".join(linhas)


# ---------------------------------------------------------------- 2. tabela de casos
def tabela_casos() -> str:
    cab = ["| ID | Entrada | Esperado | Obtido (situação, passos) | OK | Justificativa |", "|---|---|---|---|---|---|"]
    linhas = []
    for (cid, cat, entrada, formula, esperado, obtido, status, passos, ok, just, _) in testes.tabela_casos():
        rotulo = "passo" if passos == 1 else "passos"
        obt = f"{obtido} ({status}, {passos} {rotulo})" if status else f"{obtido} (construtor)"
        linhas.append(f"| {cid} | {md(entrada)} | {esperado} | {obt} | {'✓' if ok else '✗'} | {texto(just)} |")
    return "\n".join(cab + linhas)


# ---------------------------------------------------------------- 3. comparação ampla
def comparacao() -> str:
    rng = random.Random(2026)
    cab = ["| Família | Instâncias | Satisfatíveis (ref.) | MT concorda com SCC | Com força bruta também | Interrompidas |",
           "|---|---|---|---|---|---|"]
    linhas, total, concordam = [], 0, 0
    for fam in FAMILIAS:
        palavras = [gerar_instancia(fam, rng.randint(1, 12), rng.randint(2, 16), rng.randrange(10**9)).palavra
                    for _ in range(200)]
        r = comparar_com_mt(palavras, forca_bruta_ate=12)
        sat = sum(1 for x in r["linhas"] if x["referencia_scc"])
        com_bruta = sum(1 for x in r["linhas"] if x["forca_bruta"] is not None and x["concorda"])
        linhas.append(f"| `{fam}` | {r['total']} | {sat} | {r['concordam']} | {com_bruta} | {r['interrompidas']} |")
        total += r["total"]
        concordam += r["concordam"]
    malformadas = ["".join(rng.choice("()|+-01") for _ in range(rng.randint(0, 14))) for _ in range(1000)]
    r = comparar_com_mt(malformadas)
    n_malf = sum(1 for x in r["linhas"] if x["referencia_scc"] is None)
    linhas.append(f"| palavras aleatórias sobre Σ | {r['total']} | {sum(1 for x in r['linhas'] if x['referencia_scc'])} "
                  f"(e {n_malf} malformadas) | {r['concordam']} | — | {r['interrompidas']} |")
    total += r["total"]
    concordam += r["concordam"]
    return "\n".join(cab + linhas + ["", f"**Total: {concordam} de {total} execuções concordam com a referência.**"])


# ---------------------------------------------------------------- 4. teste de mutação
def mutacoes():
    """Erros propositais na δ: (descrição, chave, nova transição)."""
    d = definicao.DELTA
    return [
        ("fase 3 aceita em vez de rejeitar quando ℓ e ¬ℓ são condenados",
         ("f3_confere_d", "+f"), ("q_aceita", "+f", "R")),
        ("partida expandida ('e') tratada como não disparada",
         ("p_fim_le", "+e"), ("p_nao_condena", "+e", "L")),
        ("comparação de nomes trata bit 1 como igual a 0",
         ("c_compara_0", "1"), ("c_varre_0", "1*", "R")),
        ("candidata de nome mais longo não é descartada",
         ("c_confere_final", "0"), ("c_varre_final", "0", "R")),
        ("validação aceita cláusula com um só literal",
         ("v3", ")"), ("v7", ")", "R")),
        ("sobrevivente da comparação não é disparada",
         ("c_aplica", "-c"), ("c_aplica", "-", "L")),
        ("propagação não segue para a parceira à esquerda",
         ("p_qual_literal", "|"), ("p_vai_barra", "|", "R")),
    ], d


def teste_mutacao() -> str:
    lista, original = mutacoes()
    rng = random.Random(77)
    palavras = [c.entrada for c in testes.CASOS if c.esperado != "ValueError"]
    palavras += [gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 8), rng.randint(2, 10), s).palavra
                 for s in range(300)]
    esperado = {w: decidir_referencia(w) is True for w in palavras}
    cab = ["| Mutação na δ | Transição alterada | Execuções com resposta errada | Detectada? |",
           "|---|---|---|---|"]
    linhas = []
    for descricao, chave, nova in lista:
        delta = dict(original)
        delta[chave] = nova

        class Mutante(TuringMachine):
            pass
        Mutante.delta = delta
        erradas = 0
        for w in palavras:
            mt = Mutante(w)
            aceita, _, _ = mt.execute(10**6)
            erradas += aceita != esperado[w]
        linhas.append(f"| {texto(descricao)} | δ({chave[0]}, {md(chave[1])}) | {erradas} de {len(palavras)} | "
                      f"{'sim' if erradas else 'NÃO'} |")
    return "\n".join(cab + linhas)


def main() -> None:
    trechos = {"suite": rodar_suite, "casos": tabela_casos, "comparacao": comparacao, "mutacao": teste_mutacao}
    with open(DOC, encoding="utf-8") as f:
        doc = f.read()
    for nome, gerar in trechos.items():
        padrao = re.compile(rf"(<!-- GERADO:{nome} -->\n)(?:.*?\n)?(<!-- /GERADO:{nome} -->)", re.S)
        if not padrao.search(doc):
            raise SystemExit(f"Marcador GERADO:{nome} não encontrado")
        t0 = time.perf_counter()
        conteudo = gerar()
        print(f"{nome}: {time.perf_counter() - t0:.1f} s")
        doc = padrao.sub(lambda m: m.group(1) + conteudo + "\n" + m.group(2), doc)
    with open(DOC, "w", encoding="utf-8") as f:
        f.write(doc)
    print("Atualizado:", os.path.relpath(DOC, RAIZ))


if __name__ == "__main__":
    main()
