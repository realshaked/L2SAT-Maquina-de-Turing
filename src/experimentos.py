"""
experimentos.py — Análise empírica da complexidade de tempo da MT de L2SAT (Etapa 6).

Desenho experimental
--------------------
* Uma SÉRIE é um tipo de instância (uma ou mais famílias do gerador).
* Para cada série há 30 TAMANHOS: m = 2, 3, …, 31 cláusulas e n = m variáveis, com
  nomes de largura fixa k = ⌈log2 n⌉. Assim, |w| = m(2k + 5) é o mesmo para todas
  as instâncias de um tamanho (o enunciado pede "tamanhos de palavra").
* Para cada tamanho, 20 INSTÂNCIAS independentes (sementes distintas).
* Cada instância é EXECUTADA 10 vezes.

Instância × execução: a MT é determinística, então as 10 execuções de uma mesma
instância dão sempre o mesmo número de passos (isso é verificado e registrado).
O que varia entre elas é o tempo de relógio, afetado pelo sistema operacional.
A variação do número de passos dentro de um tamanho vem, portanto, das 20
instâncias diferentes; a variação do tempo vem das instâncias e das execuções.

Medida principal: número de transições (passos) da MT. Medida complementar:
tempo de execução em segundos (mediana das 10 execuções de cada instância).
"""

import csv
import json
import math
import os
import platform
import statistics
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from algoritmo_referencia import resolver_2sat
from codificacao import decodificar, largura_nomes, tamanho_palavra
from gerador_instancias import gerar_instancia
from maquina_turing import ACEITA, INTERROMPIDA, TuringMachine
# %% Séries e tamanhos


# ---------------------------------------------------------------------------
# Séries e tamanhos
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Serie:
    nome: str
    descricao: str
    familias: Tuple[str, ...]      # a instância i usa familias[i % len(familias)]
    m_min: int = 2
    m_max: int = 31
    instancias: int = 20           # instâncias por tamanho
    execucoes: int = 10            # execuções por instância
    semente: int = 0

    def tamanhos(self) -> List[Tuple[int, int]]:
        """Lista de (n, m), com n = m (razão cláusulas/variáveis igual a 1)."""
        return [(m, m) for m in range(self.m_min, self.m_max + 1)]


SERIES_PADRAO: Tuple[Serie, ...] = (
    Serie("principal", "metade satisfatíveis (atribuição plantada), metade insatisfatíveis (núcleo construído)",
          ("satisfativel", "insatisfativel"), semente=1),
    Serie("aleatoria", "2-SAT aleatório uniforme com m/n = 1 (região de transição de fase)",
          ("aleatoria",), semente=2),
    Serie("pior_caso", "cadeias longas de implicação (metade satisfatíveis, metade insatisfatíveis)",
          ("cadeia_sat", "cadeia_insat"), semente=3),
)


def semente_instancia(serie: Serie, m: int, i: int) -> int:
    """Semente única e reprodutível para a i-ésima instância do tamanho m da série."""
    return serie.semente * 1_000_000 + m * 1_000 + i


def limite_teorico(N: int, m: int, k: int) -> int:
    """
    Limite de passos usado nos experimentos: o dobro de uma cota superior para o custo
    da máquina (Etapa 3, Seção 5), com no máximo 2m expansões por partida:
      fase 1: 2N + 2; cada sub-rotina: (3k + 8)N + 4m(k + 2) (varreduras + desvios);
      cada partida: (2m + 1) sub-rotinas + (2m + 5) varreduras; fase 3: 2m conferências.
    Nenhuma execução correta pode alcançá-lo; se alcançar, é registrada como INTERROMPIDA.
    """
    sub = (3 * k + 8) * N + 4 * m * (k + 2)
    partidas = 2 * m * ((2 * m + 1) * sub + (2 * m + 5) * N)
    fase3 = 2 * m * (sub + 3 * N)
    return 2 * (partidas + fase3 + 2 * N + 2)
# %% Medição


# ---------------------------------------------------------------------------
# Medição
# ---------------------------------------------------------------------------
CAMPOS = ["serie", "familia", "tamanho", "n", "m", "k", "instancia", "semente", "execucao",
          "passos", "tempo_s", "resultado", "status", "satisfativel_ref", "concorda", "limite_passos"]


def medir_execucao(palavra: str, limite: int) -> Tuple[int, float, str]:
    """Uma execução da MT: (passos, tempo em segundos, situação final)."""
    mt = TuringMachine(palavra)                  # construção fora da medição de tempo
    inicio = time.perf_counter()
    _, passos, _ = mt.execute(step_limit=limite)
    return passos, time.perf_counter() - inicio, mt.status


def executar_serie(serie: Serie, progresso: Optional[Callable[[str], None]] = print) -> List[dict]:
    """Executa todas as instâncias e repetições de uma série; uma linha por execução."""
    linhas: List[dict] = []
    for n, m in serie.tamanhos():
        k = largura_nomes(n)
        N = tamanho_palavra(m, k)
        limite = limite_teorico(N, m, k)
        inicio_tamanho = time.perf_counter()
        for i in range(serie.instancias):
            familia = serie.familias[i % len(serie.familias)]
            semente = semente_instancia(serie, m, i)
            inst = gerar_instancia(familia, n, m, semente)
            sat_ref = resolver_2sat(decodificar(inst.palavra))[0]   # só para conferência
            for e in range(serie.execucoes):
                passos, tempo, status = medir_execucao(inst.palavra, limite)
                aceita = status == ACEITA
                linhas.append({
                    "serie": serie.nome, "familia": familia, "tamanho": inst.tamanho, "n": n, "m": m, "k": k,
                    "instancia": i, "semente": semente, "execucao": e + 1, "passos": passos,
                    "tempo_s": round(tempo, 9), "resultado": "ACEITA" if aceita else "REJEITA", "status": status,
                    "satisfativel_ref": sat_ref, "concorda": status != INTERROMPIDA and aceita == sat_ref,
                    "limite_passos": limite,
                })
        if progresso:
            progresso(f"[{serie.nome}] |w| = {N:4d} (m = n = {m:2d}): "
                      f"{serie.instancias} instâncias × {serie.execucoes} execuções em "
                      f"{time.perf_counter() - inicio_tamanho:6.1f} s")
    return linhas


def salvar_csv(linhas: Sequence[dict], caminho: str) -> None:
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(linhas)


def registrar_ambiente(series: Sequence[Serie], caminho: str, duracao_s: float) -> None:
    """Guarda parâmetros e ambiente da execução, para reprodutibilidade."""
    import matplotlib
    import numpy
    import pandas
    info = {
        "data": datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "plataforma": platform.platform(),
        "processador": platform.processor(),
        "numpy": numpy.__version__, "pandas": pandas.__version__, "matplotlib": matplotlib.__version__,
        "duracao_total_s": round(duracao_s, 1),
        "series": [asdict(s) for s in series],
    }
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)


def executar_experimento(series: Sequence[Serie] = SERIES_PADRAO, pasta: str = "resultados",
                         progresso: Optional[Callable[[str], None]] = print) -> List[dict]:
    """Executa todas as séries e salva resultados/dados_experimentais.csv e resultados/ambiente.json."""
    inicio = time.perf_counter()
    linhas: List[dict] = []
    for s in series:
        linhas += executar_serie(s, progresso)
        salvar_csv(linhas, os.path.join(pasta, "dados_experimentais.csv"))   # salva ao fim de cada série
    registrar_ambiente(series, os.path.join(pasta, "ambiente.json"), time.perf_counter() - inicio)
    return linhas
# %% Agregação


# ---------------------------------------------------------------------------
# Agregação
# ---------------------------------------------------------------------------
_T_975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
          10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110,
          18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
          26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042}


def t_critico(gl: int) -> float:
    """Valor crítico bicaudal de 95% da distribuição t de Student (tabela; normal acima de 30 g.l.)."""
    return _T_975.get(gl, 1.960)


def carregar_dados(caminho: str):
    import pandas as pd
    return pd.read_csv(caminho)


def _ordenar_series(df):
    """Mantém as séries na ordem em que aparecem nos dados (principal, aleatória, pior caso)."""
    import pandas as pd
    df = df.copy()
    df["serie"] = pd.Categorical(df["serie"], categories=list(dict.fromkeys(df["serie"])), ordered=True)
    return df


def por_instancia(df):
    """Uma linha por instância: passos (únicos se determinístico) e mediana do tempo das execuções."""
    df = _ordenar_series(df)
    g = df.groupby(["serie", "tamanho", "n", "m", "k", "instancia", "semente", "familia", "satisfativel_ref"],
                   as_index=False, observed=True)
    return g.agg(passos=("passos", "first"), passos_distintos=("passos", "nunique"),
                 tempo_mediana_s=("tempo_s", "median"), execucoes=("execucao", "count"),
                 resultado=("resultado", "first"), concorda=("concorda", "all"),
                 interrompidas=("status", lambda s: int((s == INTERROMPIDA).sum())),
                 limite_passos=("limite_passos", "first"))


def resumo_por_tamanho(df):
    """Estatísticas por (série, tamanho): média, desvio padrão e IC 95% dos passos; tempo; proporção SAT."""
    inst = por_instancia(df)
    g = inst.groupby(["serie", "tamanho", "n", "m", "k"], as_index=False, observed=True)
    r = g.agg(instancias=("instancia", "count"), execucoes_por_instancia=("execucoes", "min"),
              passos_media=("passos", "mean"), passos_dp=("passos", "std"),
              passos_min=("passos", "min"), passos_max=("passos", "max"),
              tempo_media_s=("tempo_mediana_s", "mean"), tempo_dp_s=("tempo_mediana_s", "std"),
              proporcao_sat=("satisfativel_ref", "mean"), deterministico=("passos_distintos", "max"),
              concordancia=("concorda", "mean"), interrompidas=("interrompidas", "sum"),
              maior_fracao_do_limite=("passos", "max"))
    r["deterministico"] = r["deterministico"] == 1
    r["ic95_passos"] = [t_critico(q - 1) * dp / math.sqrt(q) for q, dp in zip(r["instancias"], r["passos_dp"])]
    limite = inst.groupby(["serie", "tamanho"], observed=True)["limite_passos"].first().values
    r["maior_fracao_do_limite"] = r["maior_fracao_do_limite"] / limite
    r["serie"] = r["serie"].astype(str)
    return r
# %% Ajuste de modelos de crescimento


# ---------------------------------------------------------------------------
# Ajuste de modelos de crescimento
# ---------------------------------------------------------------------------
def _regressao(x, y):
    """Mínimos quadrados y = a + b x: (a, b, erro padrão de b, R²)."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float)
    b, a = np.polyfit(x, y, 1)
    resid = y - (a + b * x)
    ss_res, ss_tot = float((resid ** 2).sum()), float(((y - y.mean()) ** 2).sum())
    n = len(x)
    ep_b = math.sqrt(ss_res / (n - 2) / float(((x - x.mean()) ** 2).sum())) if n > 2 else float("nan")
    return float(a), float(b), ep_b, 1 - ss_res / ss_tot


def ajustar_modelos(N: Sequence[float], T: Sequence[float]) -> Dict[str, dict]:
    """
    Compara modelos de crescimento para a média de passos T(N):
      * potência livre   T ≈ a·N^b       (regressão em escala log-log: o expoente b é estimado);
      * linear, quadrático, cúbico  T ≈ c·N^p, p fixo, com c ajustado em escala log;
      * exponencial       T ≈ a·e^(bN)   (regressão de log T em N).
    Para cada modelo: parâmetros, R² em escala log e erro relativo médio (MAPE) em escala original.
    """
    import numpy as np
    N, T = np.asarray(N, float), np.asarray(T, float)
    lN, lT = np.log(N), np.log(T)

    def qualidade(pred):
        lpred = np.log(pred)
        r2 = 1 - float(((lT - lpred) ** 2).sum()) / float(((lT - lT.mean()) ** 2).sum())
        mape = float(np.mean(np.abs(pred - T) / T))
        return r2, mape

    modelos: Dict[str, dict] = {}
    a, b, ep_b, _ = _regressao(lN, lT)
    t = t_critico(len(N) - 2)
    pred = np.exp(a) * N ** b
    r2, mape = qualidade(pred)
    modelos["potencia"] = {"rotulo": f"a·N^{b:.2f}", "a": math.exp(a), "b": b, "ic95_b": (b - t * ep_b, b + t * ep_b),
                           "r2_log": r2, "mape": mape}
    for p, nome in ((1, "linear"), (2, "quadratico"), (3, "cubico")):
        c = float(np.exp(np.mean(lT - p * lN)))
        r2, mape = qualidade(c * N ** p)
        modelos[nome] = {"rotulo": f"c·N^{p}", "c": c, "p": p, "r2_log": r2, "mape": mape}
    a, b, _, _ = _regressao(N, lT)
    r2, mape = qualidade(np.exp(a) * np.exp(b * N))
    modelos["exponencial"] = {"rotulo": "a·e^(bN)", "a": math.exp(a), "b": b, "r2_log": r2, "mape": mape}
    return modelos
# %% Teste do modelo de custo da Etapa 3


def contar_trabalho(palavra: str) -> Dict[str, int]:
    """
    Conta, SEM executar a MT, quanto trabalho ela fará segundo a análise da Etapa 3:
      partidas   = 2m (uma por ocorrência);
      expansoes  = Σ_s E_s, em que E_s é o número de ocorrências disparadas a partir da
                   partida s (Lema 4 da Etapa 2: o ponto fixo da propagação);
      conferencias = chamadas da sub-rotina na fase 3 (para na primeira contradição);
      chamadas   = partidas + expansoes + conferencias (chamadas da sub-rotina c_*).
    Serve para testar o modelo de custo T ≈ chamadas × (α·k + β)·N contra os passos medidos.
    """
    formula = decodificar(palavra)
    lits = [lit for clausula in formula for lit in clausula]          # ocorrência o; parceira = o ^ 1
    por_literal: Dict[Tuple[str, bool], List[int]] = {}
    for o, lit in enumerate(lits):
        por_literal.setdefault(lit, []).append(o)

    def ocorrencias_do_complemento(lit) -> List[int]:
        return por_literal.get((lit[0], not lit[1]), [])

    expansoes, condenada = 0, []
    for s, lit_s in enumerate(lits):
        disparadas = set(ocorrencias_do_complemento(lit_s))
        pilha = list(disparadas)
        while pilha:
            o = pilha.pop()
            for o2 in ocorrencias_do_complemento(lits[o ^ 1]):
                if o2 not in disparadas:
                    disparadas.add(o2)
                    pilha.append(o2)
        expansoes += len(disparadas)
        condenada.append(s in disparadas)
    conferencias = 0
    for s, lit_s in enumerate(lits):                                    # fase 3, da esquerda para a direita
        if condenada[s]:
            conferencias += 1
            if any(condenada[o] for o in ocorrencias_do_complemento(lit_s)):
                break
    partidas = len(lits)
    return {"partidas": partidas, "expansoes": expansoes, "conferencias": conferencias,
            "chamadas": partidas + expansoes + conferencias}


def trabalho_por_instancia(inst):
    """Acrescenta a por_instancia() as contagens de contar_trabalho (regenerando cada instância pela semente)."""
    from gerador_instancias import gerar_instancia as gerar
    linhas = [contar_trabalho(gerar(r.familia, int(r.n), int(r.m), int(r.semente)).palavra)
              for r in inst.itertuples()]
    inst = inst.copy()
    for chave in ("partidas", "expansoes", "conferencias", "chamadas"):
        inst[chave] = [x[chave] for x in linhas]
    return inst


def ajustar_modelo_custo(inst) -> Dict[str, float]:
    """
    Ajusta, por mínimos quadrados sem intercepto, o modelo de custo da Etapa 3:
        passos − (2N + 2) ≈ α·(chamadas·k·N) + β·(chamadas·N) + γ·(partidas·N)
    (α: varreduras por bit do nome; β: varreduras fixas por chamada; γ: varreduras de
    encerramento de cada partida). Retorna os coeficientes, o R² e o erro relativo mediano.
    """
    import numpy as np
    N = inst["tamanho"].to_numpy(float)
    k = inst["k"].to_numpy(float)
    C = inst["chamadas"].to_numpy(float)
    P = inst["partidas"].to_numpy(float)
    y = inst["passos"].to_numpy(float) - (2 * N + 2)
    X = np.column_stack([C * k * N, C * N, P * N])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef
    r2 = 1 - float(((y - pred) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())
    erro = np.abs((pred + 2 * N + 2) - inst["passos"].to_numpy(float)) / inst["passos"].to_numpy(float)
    return {"alfa": float(coef[0]), "beta": float(coef[1]), "gama": float(coef[2]), "r2": r2,
            "erro_relativo_mediano": float(np.median(erro)), "erro_relativo_max": float(erro.max()),
            "previsto": pred + 2 * N + 2}


def expoente_local(N: Sequence[float], T: Sequence[float], janela: int = 7) -> List[Tuple[float, float]]:
    """Inclinação de log T × log N em janelas deslizantes: mostra como o expoente muda com N."""
    import numpy as np
    N, T = np.asarray(N, float), np.asarray(T, float)
    pontos = []
    for i in range(len(N) - janela + 1):
        _, b, _, _ = _regressao(np.log(N[i:i + janela]), np.log(T[i:i + janela]))
        pontos.append((float(np.exp(np.mean(np.log(N[i:i + janela])))), b))
    return pontos


def tabela_ajustes(resumo) -> "object":
    """DataFrame com os ajustes de cada série (sobre a média de passos por tamanho)."""
    import pandas as pd
    linhas = []
    for serie, g in resumo.groupby("serie", sort=False):
        mods = ajustar_modelos(g["tamanho"], g["passos_media"])
        pot = mods["potencia"]
        linha = {"serie": serie, "expoente_b": pot["b"], "ic95_b_inf": pot["ic95_b"][0], "ic95_b_sup": pot["ic95_b"][1],
                 "r2_potencia": pot["r2_log"]}
        for nome in ("linear", "quadratico", "cubico", "exponencial"):
            linha[f"mape_{nome}"] = mods[nome]["mape"]
            linha[f"r2_{nome}"] = mods[nome]["r2_log"]
        linha["mape_potencia"] = pot["mape"]
        linhas.append(linha)
    return pd.DataFrame(linhas)
# %% Gráficos


# ---------------------------------------------------------------------------
# Gráficos (matplotlib)
# ---------------------------------------------------------------------------
# Paleta de referência (três primeiras cores categóricas, validadas para todos os pares)
CORES = {"principal": "#2a78d6", "aleatoria": "#eb6834", "pior_caso": "#1baf7a"}
NOMES = {"principal": "principal (50% SAT)", "aleatoria": "aleatória (m/n = 1)", "pior_caso": "pior caso (cadeias)"}
TINTA, TINTA_2, TINTA_MUDA, GRADE, EIXO, FUNDO = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
REFERENCIAS = {"linear": ("c·N", (0, (1, 2))), "quadratico": ("c·N²", (0, (4, 2))), "cubico": ("c·N³", (0, (8, 2, 2, 2))),
               "exponencial": ("a·eᵇᴺ", (0, (2, 1)))}


def estilo_graficos() -> None:
    """Estilo comum: superfície clara, grade de linha fina, eixos discretos, texto em tinta neutra."""
    import matplotlib as mpl
    mpl.rcParams.update({
        "figure.facecolor": FUNDO, "axes.facecolor": FUNDO, "savefig.facecolor": FUNDO,
        "axes.edgecolor": EIXO, "axes.labelcolor": TINTA_2, "axes.titlecolor": TINTA,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.color": GRADE, "grid.linewidth": 0.6, "grid.linestyle": "-",
        "xtick.color": TINTA_MUDA, "ytick.color": TINTA_MUDA, "text.color": TINTA,
        "legend.frameon": False, "font.size": 10, "axes.titlesize": 11, "lines.linewidth": 1.8,
        "lines.markersize": 4.5, "figure.dpi": 110, "savefig.dpi": 150,
    })


def _dec(x: float, casas: int = 2) -> str:
    """Número com vírgula decimal (padrão brasileiro)."""
    return f"{x:.{casas}f}".replace(".", ",")


def _fmt_passos(v, _=None) -> str:
    if v >= 1e6:
        return f"{v / 1e6:g} mi".replace(".", ",")
    if v >= 1e3:
        return f"{v / 1e3:g} mil".replace(".", ",")
    return f"{v:g}".replace(".", ",")


def _formatar_eixo_passos(ax) -> None:
    from matplotlib.ticker import FuncFormatter
    ax.yaxis.set_major_formatter(FuncFormatter(_fmt_passos))


def _eixo_log(ax, eixo: str, marcas: Sequence[float], formatador) -> None:
    """Eixo em escala log com marcas em números simples (sem notação 2×10¹)."""
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    alvo = ax.xaxis if eixo == "x" else ax.yaxis
    (ax.set_xscale if eixo == "x" else ax.set_yscale)("log")
    alvo.set_major_locator(FixedLocator(list(marcas)))
    alvo.set_major_formatter(FuncFormatter(formatador))
    alvo.set_minor_formatter(NullFormatter())


_MARCAS_N = (10, 20, 50, 100, 200, 500)
_MARCAS_PASSOS = tuple(10.0 ** e for e in range(2, 10))


def _rotular_curva(ax, x, y, texto: str, y_max: Optional[float] = None) -> None:
    """Rótulo direto no último ponto visível da curva."""
    import numpy as np
    x, y = np.asarray(x), np.asarray(y)
    visiveis = np.nonzero(y <= y_max)[0] if y_max is not None else np.arange(len(x))
    if len(visiveis):
        i = visiveis[-1]
        ax.annotate(texto, (x[i], y[i]), xytext=(3, 0), textcoords="offset points", fontsize=8.5,
                    color=TINTA_2, va="center")


def grafico_passos(resumo, caminho: Optional[str] = None):
    """Gráfico 1: média de passos × tamanho, com barras de erro (desvio padrão), uma série por painel."""
    import matplotlib.pyplot as plt
    series = list(dict.fromkeys(resumo["serie"]))
    fig, eixos = plt.subplots(1, len(series), figsize=(4.2 * len(series), 3.8))
    for ax, s in zip(eixos, series):
        g = resumo[resumo["serie"] == s]
        ax.errorbar(g["tamanho"], g["passos_media"], yerr=g["passos_dp"], color=CORES[s], marker="o",
                    ecolor=CORES[s], elinewidth=1, capsize=2.5, label="média ± desvio padrão")
        ax.set_title(NOMES[s])
        ax.set_xlabel("tamanho da entrada |w| (símbolos)")
        ax.set_ylim(bottom=0)
        _formatar_eixo_passos(ax)
    eixos[0].set_ylabel("passos da MT (média de 20 instâncias)")
    eixos[0].legend(loc="upper left")
    fig.suptitle("Gráfico 1 — Passos × tamanho da entrada (barras: desvio padrão entre instâncias)",
                 color=TINTA, fontsize=12)
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_comparacao(resumo, caminho: Optional[str] = None):
    """Gráfico 2: crescimento observado × curvas de referência (escala linear e log-log)."""
    import matplotlib.pyplot as plt
    import numpy as np
    series = list(dict.fromkeys(resumo["serie"]))
    fig, eixos = plt.subplots(2, len(series), figsize=(4.2 * len(series), 7.4))
    for j, s in enumerate(series):
        g = resumo[resumo["serie"] == s]
        N, T = g["tamanho"].to_numpy(float), g["passos_media"].to_numpy(float)
        mods = ajustar_modelos(N, T)
        Nf = np.linspace(N.min(), N.max(), 200)
        curvas = {"linear": mods["linear"]["c"] * Nf, "quadratico": mods["quadratico"]["c"] * Nf ** 2,
                  "cubico": mods["cubico"]["c"] * Nf ** 3,
                  "exponencial": mods["exponencial"]["a"] * np.exp(mods["exponencial"]["b"] * Nf)}
        for i, ax in enumerate(eixos[:, j]):
            y_max = T.max() * 1.25 if i == 0 else T.max() * 3
            for nome, y in curvas.items():
                if i == 0 and nome == "exponencial":       # no painel linear, só as potências (rótulo direto)
                    continue
                rot, tracejado = REFERENCIAS[nome]
                ax.plot(Nf, y, color=TINTA_MUDA, linestyle=tracejado, linewidth=1.2,
                        label=f"{rot} (erro médio {mods[nome]['mape']:.0%})")
                if i == 0:
                    _rotular_curva(ax, Nf, y, rot.split("·")[-1], y_max)
            ax.plot(N, T, color=CORES[s], marker="o", linestyle="none",
                    label=f"observado (ajuste: N^{_dec(mods['potencia']['b'])})")
            ax.set_xlabel("tamanho da entrada |w| (símbolos)")
            if i == 0:
                ax.set_title(NOMES[s])
                ax.set_ylim(0, y_max)
                _formatar_eixo_passos(ax)
            else:
                _eixo_log(ax, "x", [m for m in _MARCAS_N if N.min() * 0.8 <= m <= N.max() * 1.25], lambda v, _: f"{v:g}")
                _eixo_log(ax, "y", _MARCAS_PASSOS, _fmt_passos)
                ax.set_ylim(T.min() / 3, y_max)
                ax.legend(loc="upper left", fontsize=7.5)
        eixos[0, j].set_ylabel("média de passos" if j == 0 else "")
        eixos[1, j].set_ylabel("média de passos (escala log)" if j == 0 else "")
    fig.suptitle("Gráfico 2 — Crescimento observado × curvas de referência ajustadas (acima: escala linear, "
                 "potências; abaixo: log-log, com a exponencial)", color=TINTA, fontsize=12)
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_tempo(resumo, caminho: Optional[str] = None):
    """Gráfico 3: tempo de execução (s) × tamanho da entrada, com barras de erro."""
    import matplotlib.pyplot as plt
    series = list(dict.fromkeys(resumo["serie"]))
    fig, eixos = plt.subplots(1, len(series), figsize=(4.2 * len(series), 3.8))
    for ax, s in zip(eixos, series):
        g = resumo[resumo["serie"] == s]
        ax.errorbar(g["tamanho"], g["tempo_media_s"], yerr=g["tempo_dp_s"], color=CORES[s], marker="o",
                    elinewidth=1, capsize=2.5, label="média ± desvio padrão")
        ax.set_title(NOMES[s])
        ax.set_xlabel("tamanho da entrada |w| (símbolos)")
        ax.set_ylim(bottom=0)
    eixos[0].set_ylabel("tempo de execução (s)")
    eixos[0].legend(loc="upper left")
    fig.suptitle("Gráfico 3 — Tempo de execução × tamanho (mediana de 10 execuções por instância)",
                 color=TINTA, fontsize=12)
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_expoente_local(resumo, caminho: Optional[str] = None):
    """Gráfico 4: expoente local (inclinação log-log em janelas de 7 tamanhos) × tamanho."""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for p, rot in ((1, "linear (N¹)"), (2, "quadrático (N²)"), (3, "cúbico (N³)")):
        ax.axhline(p, color=EIXO, linewidth=1)
        ax.text(1.01, p, rot, transform=ax.get_yaxis_transform(), va="center", ha="left",
                color=TINTA_MUDA, fontsize=8.5)
    centros = []
    for s in dict.fromkeys(resumo["serie"]):
        g = resumo[resumo["serie"] == s]
        pts = expoente_local(g["tamanho"], g["passos_media"])
        centros += [x for x, _ in pts]
        ax.plot([x for x, _ in pts], [b for _, b in pts], color=CORES[s], marker="o", label=NOMES[s])
    ax.set_xlabel("tamanho da entrada |w| (centro da janela, escala log)")
    _eixo_log(ax, "x", [m for m in _MARCAS_N if min(centros) * 0.8 <= m <= max(centros) * 1.25], lambda v, _: f"{v:g}")
    ax.set_ylabel("expoente local  d log T / d log N")
    ax.set_ylim(0, 4)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Gráfico 4 — Expoente local do crescimento (janelas de 7 tamanhos)")
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_tempo_por_passo(inst, caminho: Optional[str] = None):
    """Gráfico 5: tempo × passos para todas as instâncias (o tempo acompanha o número de passos?)."""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for s in dict.fromkeys(inst["serie"]):
        g = inst[inst["serie"] == s]
        ax.scatter(g["passos"], g["tempo_mediana_s"], s=10, color=CORES[s], alpha=0.6, linewidths=0, label=NOMES[s])
    _eixo_log(ax, "x", _MARCAS_PASSOS, _fmt_passos)
    _eixo_log(ax, "y", [10.0 ** e for e in range(-6, 2)], lambda v, _: f"{v:g}".replace(".", ","))
    ax.set_xlim(inst["passos"].min() / 2, inst["passos"].max() * 2)
    ax.set_ylim(inst["tempo_mediana_s"].min() / 2, inst["tempo_mediana_s"].max() * 2)
    ax.set_xlabel("passos da MT (escala log)")
    ax.set_ylabel("tempo, mediana de 10 execuções (s, log)")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("Gráfico 5 — Tempo de execução × número de passos (uma marca por instância)")
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_sat_unsat(inst, caminho: Optional[str] = None):
    """Gráfico 6: média de passos de instâncias satisfatíveis × insatisfatíveis, por série."""
    import matplotlib.pyplot as plt
    series = list(dict.fromkeys(inst["serie"]))
    fig, eixos = plt.subplots(1, len(series), figsize=(4.2 * len(series), 3.6))
    for ax, s in zip(eixos, series):
        g = inst[inst["serie"] == s]
        for sat, marcador, rot in ((True, "o", "satisfatíveis"), (False, "s", "insatisfatíveis")):
            h = g[g["satisfativel_ref"] == sat].groupby("tamanho")["passos"].mean()
            if len(h):
                ax.plot(h.index, h.values, color=CORES[s], marker=marcador,
                        linestyle="-" if sat else (0, (4, 2)), label=rot,
                        markerfacecolor=CORES[s] if sat else FUNDO)
        ax.set_title(NOMES[s])
        ax.set_xlabel("tamanho da entrada |w| (símbolos)")
        ax.set_ylim(bottom=0)
        _formatar_eixo_passos(ax)
        ax.legend(loc="upper left", fontsize=8)
    eixos[0].set_ylabel("média de passos")
    fig.suptitle("Gráfico 6 — Passos de instâncias satisfatíveis × insatisfatíveis", color=TINTA, fontsize=12)
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def grafico_modelo_custo(inst, caminho: Optional[str] = None):
    """Gráfico 7: passos medidos × passos previstos pelo modelo de custo da Etapa 3 (uma marca por instância)."""
    import matplotlib.pyplot as plt
    import numpy as np
    fit = ajustar_modelo_custo(inst)
    prev = fit["previsto"]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    lim = (min(prev.min(), inst["passos"].min()) / 2, max(prev.max(), inst["passos"].max()) * 2)
    ax.plot(lim, lim, color=TINTA_MUDA, linewidth=1, linestyle=(0, (4, 2)), label="previsto = medido")
    for s in dict.fromkeys(inst["serie"]):
        sel = (inst["serie"] == s).to_numpy()
        ax.scatter(prev[sel], inst["passos"].to_numpy()[sel], s=10, color=CORES[s], alpha=0.6, linewidths=0,
                   label=NOMES[s])
    _eixo_log(ax, "x", _MARCAS_PASSOS, _fmt_passos)
    _eixo_log(ax, "y", _MARCAS_PASSOS, _fmt_passos)
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ax.set_xlabel("passos previstos: chamadas × (α·k + β)·N + γ·partidas·N + 2N + 2")
    ax.set_ylabel("passos medidos")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title(f"Gráfico 7 — Modelo de custo × medição (R² = {_dec(fit['r2'], 4)}, "
                 f"erro mediano {_dec(100 * fit['erro_relativo_mediano'], 1)}%)")
    fig.tight_layout()
    if caminho:
        fig.savefig(caminho, bbox_inches="tight")
    return fig


def mecanismo_por_serie(inst):
    """
    Por série: como o trabalho cresce com m. E_s é o número de expansões de uma partida
    (tamanho do conjunto alcançado); chamadas = partidas + expansões + conferências.
    """
    import numpy as np
    import pandas as pd
    linhas = []
    for s, g in inst.groupby("serie", observed=True, sort=False):
        t = g.groupby("m").agg(N=("tamanho", "first"), k=("k", "first"), C=("chamadas", "mean"),
                               E=("expansoes", "mean"), P=("partidas", "first"), T=("passos", "mean"))
        m = t.index.to_numpy(float)
        e_por_partida = (t["E"] / t["P"]).to_numpy(float)
        validos = e_por_partida > 0
        linhas.append({
            "serie": str(s),
            "expoente_E_por_partida_em_m": float(np.polyfit(np.log(m[validos]), np.log(e_por_partida[validos]), 1)[0]),
            "E_por_partida_maior_m": float(e_por_partida[-1]),
            "partidas_maior_m": int(t["P"].iloc[-1]),
            "expoente_chamadas_em_m": float(np.polyfit(np.log(m), np.log(t["C"]), 1)[0]),
            "expoente_passos_em_N": float(np.polyfit(np.log(t["N"]), np.log(t["T"]), 1)[0]),
        })
    return pd.DataFrame(linhas)


def expoente_aparente_do_modelo(resumo, fit: Dict[str, float], e_por_partida) -> float:
    """
    Expoente que o modelo de custo produziria na MESMA faixa de tamanhos se cada partida
    expandisse e_por_partida(m) ocorrências: T(N) = C·(α·k + β)·N + γ·2m·N, C = 2m(1 + e(m)).
    """
    import numpy as np
    g = resumo.drop_duplicates("m").sort_values("m")
    m, k, N = (g[c].to_numpy(float) for c in ("m", "k", "tamanho"))
    C = 2 * m * (1 + e_por_partida(m))
    T = C * (fit["alfa"] * k + fit["beta"]) * N + fit["gama"] * 2 * m * N + 2 * N + 2
    return float(np.polyfit(np.log(N), np.log(T), 1)[0])


def gerar_graficos(df, pasta: str) -> List[str]:
    """Gera todos os gráficos em `pasta` e retorna os caminhos."""
    estilo_graficos()
    os.makedirs(pasta, exist_ok=True)
    resumo, inst = resumo_por_tamanho(df), por_instancia(df)
    inst_trabalho = trabalho_por_instancia(inst)
    arquivos = [
        (grafico_passos, resumo, "grafico1_passos_vs_tamanho.png"),
        (grafico_comparacao, resumo, "grafico2_comparacao_curvas.png"),
        (grafico_tempo, resumo, "grafico3_tempo_vs_tamanho.png"),
        (grafico_expoente_local, resumo, "grafico4_expoente_local.png"),
        (grafico_tempo_por_passo, inst, "grafico5_tempo_vs_passos.png"),
        (grafico_sat_unsat, inst, "grafico6_sat_vs_unsat.png"),
        (grafico_modelo_custo, inst_trabalho, "grafico7_modelo_de_custo.png"),
    ]
    import matplotlib.pyplot as plt
    caminhos = []
    for funcao, dados, nome in arquivos:
        caminho = os.path.join(pasta, nome)
        fig = funcao(dados, caminho)
        plt.close(fig)
        caminhos.append(caminho)
    return caminhos
