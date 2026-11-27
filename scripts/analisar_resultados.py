"""
Gera gráficos, tabelas e ajustes a partir de <pasta>/dados_experimentais.csv,
sem executar a MT de novo.

Uso (na raiz do projeto):  python scripts/analisar_resultados.py [--pasta resultados] [--doc]

Saídas: <pasta>/resumo_por_tamanho.csv, <pasta>/ajustes.csv e <pasta>/graficos/*.png.
Com --doc, também preenche as tabelas geradas de docs/etapa6_experimentos.md.
"""
import argparse
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

import experimentos as ex  # noqa: E402

DOC = os.path.join(RAIZ, "docs", "etapa6_experimentos.md")


def mil(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def dec(x: float, casas: int = 2) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def tabela_resumo_md(resumo) -> str:
    linhas = ["| Série | \\|w\\| | n = m | k | Passos (média) | Desvio padrão | IC 95% (±) | Mín. | Máx. | "
              "Tempo médio (s) | % SAT |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in resumo.iterrows():
        linhas.append(f"| {r.serie} | {r.tamanho} | {r.m} | {r.k} | {mil(r.passos_media)} | {mil(r.passos_dp)} | "
                      f"{mil(r.ic95_passos)} | {mil(r.passos_min)} | {mil(r.passos_max)} | "
                      f"{dec(r.tempo_media_s, 4)} | {pct(r.proporcao_sat)} |")
    return "\n".join(linhas)


def tabela_ajustes_md(aj) -> str:
    linhas = ["| Série | Expoente b (T ≈ a·N^b) | IC 95% de b | R² (log) | Erro médio: c·N | c·N² | c·N³ | "
              "a·e^(bN) | a·N^b |",
              "|---|---|---|---|---|---|---|---|---|"]
    for _, r in aj.iterrows():
        linhas.append(f"| {r.serie} | **{dec(r.expoente_b)}** | [{dec(r.ic95_b_inf)}; {dec(r.ic95_b_sup)}] | "
                      f"{dec(r.r2_potencia, 4)} | {pct(r.mape_linear)} | {pct(r.mape_quadratico)} | "
                      f"{pct(r.mape_cubico)} | {pct(r.mape_exponencial)} | {pct(r.mape_potencia)} |")
    return "\n".join(linhas)


def modelo_md(fit, mec, faixa) -> str:
    linhas = [
        "| Coeficiente | Significado | Valor ajustado |",
        "|---|---|---|",
        f"| α | varreduras por bit do nome, por chamada da sub-rotina | {dec(fit['alfa'])} |",
        f"| β | varreduras fixas por chamada (marcar candidatas, conferir, aplicar, buscar a próxima disparada) "
        f"| {dec(fit['beta'])} |",
        f"| γ | varreduras de encerramento de cada partida | {dec(fit['gama'])} |",
        "",
        f"**R² = {dec(fit['r2'], 6)}**; erro relativo mediano **{dec(100 * fit['erro_relativo_mediano'])}%**; "
        f"maior erro relativo {dec(100 * fit['erro_relativo_max'])}% (sobre {mil(len(fit['previsto']))} instâncias).",
        "",
        "| Série | Expansões por partida, E_s (maior m) | E_s cresce como | Chamadas da sub-rotina crescem como | "
        "Passos crescem como |",
        "|---|---|---|---|---|",
    ]
    for _, r in mec.iterrows():
        linhas.append(f"| {r.serie} | {dec(r.E_por_partida_maior_m, 1)} (de no máximo {r.partidas_maior_m}) | "
                      f"m^{dec(r.expoente_E_por_partida_em_m)} | m^{dec(r.expoente_chamadas_em_m)} | "
                      f"N^{dec(r.expoente_passos_em_N)} |")
    linhas += ["", f"Expoente aparente que o modelo de custo produz **nesta mesma faixa de tamanhos**: "
                   f"**{dec(faixa[0])}** se nenhuma partida expandisse (E_s = 0, melhor caso) e "
                   f"**{dec(faixa[1])}** se toda partida expandisse todas as 2m ocorrências (pior caso teórico)."]
    return "\n".join(linhas)


def destaques_md(inst, resumo) -> str:
    """Números citados na discussão, calculados aqui para não serem digitados à mão."""
    import numpy as np
    linhas = []
    ale = inst[inst["serie"] == "aleatoria"]
    por_tam = ale.groupby("tamanho")["satisfativel_ref"].mean()
    linhas.append(f"- Série aleatória: **{pct(ale['satisfativel_ref'].mean())}** das 600 instâncias são satisfatíveis "
                  f"(entre {pct(por_tam.min())} e {pct(por_tam.max())} por tamanho; "
                  f"{pct(por_tam.iloc[:10].mean())} nos 10 menores tamanhos e {pct(por_tam.iloc[-10:].mean())} "
                  f"nos 10 maiores).")
    for s in dict.fromkeys(inst["serie"]):
        g = inst[inst["serie"] == s]
        maior = g[g["tamanho"] == g["tamanho"].max()]
        sat, unsat = maior[maior["satisfativel_ref"]]["passos"], maior[~maior["satisfativel_ref"]]["passos"]
        cv = maior["passos"].std() / maior["passos"].mean()
        texto = f"- Série {s}, maior tamanho (|w| = {g['tamanho'].max()}): coeficiente de variação dos passos " \
                f"entre as 20 instâncias = **{dec(cv)}**"
        if len(sat) and len(unsat):
            texto += f"; média das insatisfatíveis / média das satisfatíveis = **{dec(unsat.mean() / sat.mean(), 1)}×**"
        linhas.append(texto + ".")
    ns = 1e9 * inst["tempo_mediana_s"] / inst["passos"]
    corr = np.corrcoef(np.log(inst["passos"]), np.log(inst["tempo_mediana_s"]))[0, 1]
    b = np.polyfit(np.log(inst["passos"]), np.log(inst["tempo_mediana_s"]), 1)[0]
    grandes = ns[inst["passos"] >= 100_000]
    linhas.append(f"- Tempo × passos (todas as instâncias): correlação em escala log = **{dec(corr, 4)}**; "
                  f"inclinação log-log = **{dec(b, 3)}**; tempo por passo nas execuções com ao menos 100 mil passos: "
                  f"mediana **{dec(grandes.median(), 0)} ns** (de {dec(grandes.min(), 0)} a {dec(grandes.max(), 0)} ns).")
    return "\n".join(linhas)


def verificacoes_md(df, resumo, amb) -> str:
    inst = ex.por_instancia(df)
    total = len(df)
    linhas = [
        f"- Execuções: **{mil(total)}** ({resumo['serie'].nunique()} séries × {resumo.groupby('serie').size().iloc[0]} "
        f"tamanhos × {int(resumo['instancias'].min())} instâncias × {int(resumo['execucoes_por_instancia'].min())} "
        f"execuções).",
        f"- Instâncias distintas: **{mil(len(inst))}**; tamanhos de palavra distintos por série: "
        f"{', '.join(f'{s}: {g.tamanho.nunique()}' for s, g in resumo.groupby('serie', sort=False))}.",
        f"- Determinismo: em **{int(resumo['deterministico'].sum())} de {len(resumo)}** grupos (série × tamanho), "
        f"as 10 execuções de cada instância deram exatamente o mesmo número de passos.",
        f"- Concordância com a referência (SCC): **{dec(100 * df['concorda'].mean())}%** das execuções.",
        f"- Execuções interrompidas pelo limite de passos: **{int(resumo['interrompidas'].sum())}**; a execução "
        f"que mais se aproximou do limite usou {dec(100 * resumo['maior_fracao_do_limite'].max())}% dele.",
        f"- Ambiente: Python {amb.get('python')}, {amb.get('plataforma')}; duração total "
        f"{dec(amb.get('duracao_total_s', 0) / 60, 1)} min; concluído em {amb.get('data')}.",
    ]
    return "\n".join(linhas)


def preencher_doc(trechos) -> None:
    with open(DOC, encoding="utf-8") as f:
        doc = f.read()
    for nome, conteudo in trechos.items():
        padrao = re.compile(rf"(<!-- GERADO:{nome} -->\n)(?:.*?\n)?(<!-- /GERADO:{nome} -->)", re.S)
        if not padrao.search(doc):
            raise SystemExit(f"Marcador GERADO:{nome} não encontrado em {DOC}")
        doc = padrao.sub(lambda m: m.group(1) + conteudo + "\n" + m.group(2), doc)
    with open(DOC, "w", encoding="utf-8") as f:
        f.write(doc)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--pasta", default=os.path.join(RAIZ, "resultados"))
    p.add_argument("--doc", action="store_true", help="preenche as tabelas de docs/etapa6_experimentos.md")
    a = p.parse_args()
    df = ex.carregar_dados(os.path.join(a.pasta, "dados_experimentais.csv"))
    resumo = ex.resumo_por_tamanho(df)
    aj = ex.tabela_ajustes(resumo)
    resumo.to_csv(os.path.join(a.pasta, "resumo_por_tamanho.csv"), index=False)
    aj.to_csv(os.path.join(a.pasta, "ajustes.csv"), index=False)
    inst = ex.trabalho_por_instancia(ex.por_instancia(df))
    fit = ex.ajustar_modelo_custo(inst)
    inst["passos_previstos_modelo"] = fit["previsto"].round(0)
    inst.to_csv(os.path.join(a.pasta, "por_instancia.csv"), index=False)
    mec = ex.mecanismo_por_serie(inst)
    faixa = (ex.expoente_aparente_do_modelo(resumo, fit, lambda m: 0 * m),
             ex.expoente_aparente_do_modelo(resumo, fit, lambda m: 2 * m))
    caminhos = ex.gerar_graficos(df, os.path.join(a.pasta, "graficos"))
    print("Gráficos:", *[os.path.relpath(c, RAIZ) for c in caminhos], sep="\n  ")
    print(aj.round(3).to_string(index=False))
    print(mec.round(3).to_string(index=False))
    print(f"modelo: α={fit['alfa']:.3f} β={fit['beta']:.3f} γ={fit['gama']:.3f} R²={fit['r2']:.6f}; "
          f"faixa de expoentes do modelo: {faixa[0]:.2f} a {faixa[1]:.2f}")
    if a.doc:
        amb_caminho = os.path.join(a.pasta, "ambiente.json")
        amb = json.load(open(amb_caminho, encoding="utf-8")) if os.path.exists(amb_caminho) else {}
        preencher_doc({"verificacoes": verificacoes_md(df, resumo, amb), "ajustes": tabela_ajustes_md(aj),
                       "modelo": modelo_md(fit, mec, faixa), "destaques": destaques_md(inst, resumo),
                       "resumo": tabela_resumo_md(resumo)})
        print("Atualizado:", os.path.relpath(DOC, RAIZ))


if __name__ == "__main__":
    main()
