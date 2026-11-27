"""
Regenera, a partir de src/delta_l2sat.py, as tabelas da definição formal:

  * docs/etapa3_definicao_formal.md — trechos entre <!-- GERADO:nome --> e <!-- /GERADO:nome -->
  * docs/delta_l2sat_completa.csv   — δ completa, uma linha por transição

Uso (na raiz do projeto):  python scripts/atualizar_tabelas_delta.py
"""
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

import delta_l2sat as d  # noqa: E402

DOC = os.path.join(RAIZ, "docs", "etapa3_definicao_formal.md")
CSV = os.path.join(RAIZ, "docs", "delta_l2sat_completa.csv")

TRECHOS = {
    "resumo": lambda: f"**{d.resumo()}.** Verificação estrutural: "
                      + ("OK." if not d.verificar_estrutura() else str(d.verificar_estrutura())),
    "estados": d.tabela_estados_markdown,
    "gamma": d.tabela_gamma_markdown,
    "regras": d.tabela_regras_markdown,
    "diagrama": lambda: "```mermaid\n" + d.diagrama_mermaid() + "\n```",
}


def main() -> None:
    with open(DOC, encoding="utf-8") as f:
        texto = f.read()
    for nome, gerar in TRECHOS.items():
        padrao = re.compile(rf"(<!-- GERADO:{nome} -->\n)(?:.*?\n)?(<!-- /GERADO:{nome} -->)", re.S)
        if not padrao.search(texto):
            raise SystemExit(f"Marcador GERADO:{nome} não encontrado em {DOC}")
        conteudo = gerar()
        texto = padrao.sub(lambda m: m.group(1) + conteudo + "\n" + m.group(2), texto)
    with open(DOC, "w", encoding="utf-8") as f:
        f.write(texto)
    d.exportar_csv(CSV)
    print(f"Atualizado: {os.path.relpath(DOC, RAIZ)} e {os.path.relpath(CSV, RAIZ)} ({len(d.DELTA)} transições)")


if __name__ == "__main__":
    main()
