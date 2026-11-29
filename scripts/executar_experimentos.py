"""
Executa o experimento de complexidade e salva os dados brutos.

Uso (na raiz do projeto):
    python scripts/executar_experimentos.py                 # experimento completo (cerca de 15 minutos num PC comum)
    python scripts/executar_experimentos.py --m-max 12 --execucoes 2 --pasta resultados_teste   # versão reduzida

Saídas: <pasta>/dados_experimentais.csv (uma linha por execução) e <pasta>/ambiente.json.
Depois, gere gráficos e tabelas com:  python scripts/analisar_resultados.py --pasta <pasta>
"""
import argparse
import dataclasses
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from experimentos import SERIES_PADRAO, executar_experimento  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pasta", default=os.path.join(RAIZ, "resultados"))
    p.add_argument("--series", nargs="*", default=[s.nome for s in SERIES_PADRAO])
    p.add_argument("--m-max", type=int, default=None, help="maior número de cláusulas (padrão: 31, ou seja, 30 tamanhos)")
    p.add_argument("--instancias", type=int, default=None, help="instâncias por tamanho (padrão: 20)")
    p.add_argument("--execucoes", type=int, default=None, help="execuções por instância (padrão: 10)")
    a = p.parse_args()
    series = []
    for s in SERIES_PADRAO:
        if s.nome not in a.series:
            continue
        mudancas = {k: v for k, v in (("m_max", a.m_max), ("instancias", a.instancias),
                                       ("execucoes", a.execucoes)) if v is not None}
        series.append(dataclasses.replace(s, **mudancas))
    linhas = executar_experimento(series, a.pasta, progresso=lambda t: print(t, flush=True))
    destino = os.path.relpath(os.path.join(a.pasta, "dados_experimentais.csv"), RAIZ).replace(os.sep, "/")
    print(f"Concluído: {len(linhas)} execuções salvas em {destino}")


if __name__ == "__main__":
    main()
