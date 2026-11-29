"""
delta_l2sat.py — Definição formal da Máquina de Turing que decide L2SAT.

Este módulo É a 7-upla  M = (Q, Σ, Γ, δ, q0, B, F)  escrita como dados Python.
As tabelas do relatório (docs/etapa3_definicao_formal.md e notebook) são
geradas a partir das estruturas daqui, de modo que a definição apresentada e a
máquina executada são, por construção, a mesma.

Entrada: fórmula 2-FNC em que cada variável é uma letra minúscula a–z e a negação é o
prefixo '-', por exemplo  (a|-b)(b|c).  Σ = { ( ) | - a … z }.

Visão geral (detalhes em docs/etapa3_definicao_formal.md):

  Fase 1  (q0, v1..v7, v_retorna)   valida a sintaxe da entrada e escreve o
                                    marcador de início '#P' à esquerda dela;
  Fase 2  (p_*)                     para cada ocorrência de literal ℓ, propaga
                                    marcas de "disparo" e decide se ℓ ⇝ ¬ℓ
                                    (ocorrência condenada);
  Sub-rotina (c_*)                  lê o literal de origem, guarda-o no estado e dispara
                                    todas as ocorrências do literal complementar;
  Fase 3  (f3_*)                    rejeita se houver condenadas de ℓ e de ¬ℓ;
                                    caso contrário, aceita.

Convenção de símbolos de Γ:
  * cada ocorrência de literal tem um DELIMITADOR que a precede: '(' para o 1º
    literal e '|' para o 2º. As marcas da ocorrência ficam nesse delimitador:
        delimitador = base + teste + propagação
        teste:      ''  não testada | 'n' testada e não condenada | 'd' condenada
        propagação: ''  neutra | 'f' disparada | 'e' disparada e expandida
    por exemplo '(', '|d', '(nf', '|de'.
  * as letras a–z, o '-' e o ')' nunca são alterados;
  * marcadores de início de fita: '#P' (fase 2) e '#Q' (fase 3);
  * branco: '_'.
"""

import re
from typing import Callable, Dict, Iterable, List, Optional, Tuple, Union

# ---------------------------------------------------------------------------
# Tipos
# ---------------------------------------------------------------------------
Estado = str
Simbolo = str
Movimento = str  # 'L' ou 'R'
Delta = Dict[Tuple[Estado, Simbolo], Tuple[Estado, Simbolo, Movimento]]
# %% Alfabetos Σ e Γ e o branco B

# ---------------------------------------------------------------------------
# Σ, B e Γ
# ---------------------------------------------------------------------------
BRANCO: Simbolo = "_"                       # B
MARCADOR_FASE2: Simbolo = "#P"
MARCADOR_FASE3: Simbolo = "#Q"
MARCADORES = (MARCADOR_FASE2, MARCADOR_FASE3)

LETRAS: Tuple[Simbolo, ...] = tuple("abcdefghijklmnopqrstuvwxyz")
NEGACAO: Simbolo = "-"
SIGMA: Tuple[Simbolo, ...] = ("(", ")", "|", NEGACAO) + LETRAS

BASES = ("(", "|")
TESTES = ("", "n", "d")          # não testada, testada (não condenada), condenada
PROPAGACOES = ("", "f", "e")     # neutra, disparada, disparada e expandida
FECHA = ")"
SINAIS = ("+", "-")              # sinal do literal de origem guardado nos estados da sub-rotina


def delimitador(base: str, teste: str = "", prop: str = "") -> Simbolo:
    """Monta o símbolo do delimitador, por exemplo delimitador('|', 'd', 'f') = '|df'."""
    return base + teste + prop


def partes_delim(x: Simbolo) -> Tuple[str, str, str]:
    """Decompõe um delimitador em (base, teste, propagação)."""
    resto = x[1:]
    teste = resto[0] if resto[:1] in ("n", "d") else ""
    return x[0], teste, resto[len(teste):]


def eh_delimitador(x: Simbolo) -> bool:
    return x[:1] in BASES


def delims(base: Optional[str] = None, teste: Optional[Iterable[str]] = None,
           prop: Optional[Iterable[str]] = None) -> Tuple[Simbolo, ...]:
    """Seleciona delimitadores por base, teste e propagação (None = todos)."""
    bases = BASES if base is None else (base,)
    testes = TESTES if teste is None else tuple(teste)
    props = PROPAGACOES if prop is None else tuple(prop)
    return tuple(delimitador(b, t, p) for b in bases for t in testes for p in props)


DELIM_ABRE = delims("(")
DELIM_BARRA = delims("|")
DELIMITADORES = DELIM_ABRE + DELIM_BARRA

GAMMA: Tuple[Simbolo, ...] = (
    DELIMITADORES + (FECHA, NEGACAO) + LETRAS + MARCADORES + (BRANCO,)
)

# Símbolos que a cabeça atravessa sem alterar: tudo o que está na fita, exceto marcadores e branco
INTERNOS = tuple(x for x in GAMMA if x not in MARCADORES and x != BRANCO)


def oposto(s: str) -> str:
    return "-" if s == "+" else "+"
# %% Estados Q, estado inicial q0 e estados de aceitação F


# ---------------------------------------------------------------------------
# Q, q0, F
# ---------------------------------------------------------------------------
Q0: Estado = "q0"
Q_ACEITA: Estado = "q_aceita"
Q_REJEITA: Estado = "q_rejeita"
F = frozenset({Q_ACEITA})

# Descrição de cada família de estados: (fase, finalidade, quando é acessado, quando sai).
# Nomes terminados em "_σx" valem para cada sinal σ ∈ {+, -} e cada letra x (52 estados);
# nomes terminados em "_x" valem para cada letra x (26 estados).
DESCRICAO_ESTADOS: Dict[Estado, Tuple[str, str, str, str]] = {}


def _descreve(estado: str, fase: str, finalidade: str, acesso: str, saida: str) -> None:
    DESCRICAO_ESTADOS[estado] = (fase, finalidade, acesso, saida)


_F1, _F2, _SUB, _F3, _FIM = ("1 Validação", "2 Propagação", "Sub-rotina", "3 Conferência", "Parada")

_descreve("q0", _F1, "Estado inicial; espera o '(' da primeira cláusula.",
          "Início da computação, cabeça na primeira célula da entrada.",
          "'(' → v1. Qualquer outro símbolo, ou branco (entrada vazia) → q_rejeita.")
_descreve("v1", _F1, "Espera o 1º literal: '-' (negado) ou uma letra.", "Após ler '('.",
          "'-' → v2. Letra → v3. Outro → q_rejeita.")
_descreve("v2", _F1, "Espera a letra do 1º literal, depois do '-'.", "Após o '-' do 1º literal.",
          "Letra → v3. Outro → q_rejeita.")
_descreve("v3", _F1, "1º literal completo; espera a barra.", "Após a letra do 1º literal.",
          "'|' → v4. Outro → q_rejeita.")
_descreve("v4", _F1, "Espera o 2º literal: '-' ou uma letra.", "Após '|'.",
          "'-' → v5. Letra → v6. Outro → q_rejeita.")
_descreve("v5", _F1, "Espera a letra do 2º literal, depois do '-'.", "Após o '-' do 2º literal.",
          "Letra → v6. Outro → q_rejeita.")
_descreve("v6", _F1, "2º literal completo; espera ')'.", "Após a letra do 2º literal.",
          "')' → v7. Outro → q_rejeita.")
_descreve("v7", _F1, "Cláusula completa (estado final do autômato de validação).", "Após ')'.",
          "'(' → v1. Branco → v_retorna (entrada bem formada). Outro → q_rejeita.")
_descreve("v_retorna", _F1, "Volta ao início e escreve o marcador '#P' no branco à esquerda da entrada.",
          "Entrada bem formada (v7 leu o branco final).",
          "Ao ler o branco à esquerda: escreve '#P' → p_busca_teste.")

_descreve("p_busca_teste", _F2, "Procura a próxima ocorrência não testada (delimitador '(' ou '|' sem marcas).",
          "Após escrever '#P' ou após limpar as marcas de uma partida.",
          "Delimitador não testado → c_le. Branco → p_inicia_fase3.")
_descreve("p_busca_disparada", _F2, "Procura um delimitador com a marca de disparo 'f' (ocorrência disparada "
          "e ainda não expandida).", "Retorno da sub-rotina com marcador '#P'.",
          "Encontrou: troca 'f' por 'e' (expandida); '(' → p_vai_barra, '|' → p_parceira_esq. "
          "Branco → p_fim_volta (ponto fixo).")
_descreve("p_vai_barra", _F2, "Anda para a direita sobre o 1º literal até a '|' da cláusula.",
          "A ocorrência expandida é o 1º literal (a parceira é o 2º).",
          "'|' (com qualquer marca) → c_le, que lê o 2º literal.")
_descreve("p_parceira_esq", _F2, "Lê a letra do 1º literal, logo à esquerda da '|'.",
          "A ocorrência expandida é o 2º literal (a parceira é o 1º).", "Letra x → p_esq_x.")
_descreve("p_esq_x", _F2, "Guarda a letra x e olha a célula anterior: '-' indica literal negado; '(' indica positivo.",
          "Após p_parceira_esq.", "'-' → c_carrega_-x. '(' (com qualquer marca) → c_carrega_+x.")
_descreve("p_fim_volta", _F2, "Ponto fixo atingido; volta ao marcador.", "p_busca_disparada leu o branco.",
          "Ao ler '#P' → p_fim_busca.")
_descreve("p_fim_busca", _F2, "Procura a ocorrência de partida (primeiro delimitador com teste vazio) e lê a "
          "sua marca de disparo: disparada significa ℓ ⇝ ¬ℓ.", "Após voltar ao marcador.",
          "Disparada ('f' ou 'e'): grava 'd' (condenada). Neutra: grava 'n'. → p_limpa_dir.")
_descreve("p_limpa_dir", _F2, "Apaga as marcas de disparo ('f', 'e') à direita.",
          "Após gravar o resultado da partida.", "Ao ler o branco → p_limpa_esq.")
_descreve("p_limpa_esq", _F2, "Apaga as marcas de disparo à esquerda.", "Após p_limpa_dir.",
          "Ao ler '#P' → p_busca_teste.")
_descreve("p_inicia_fase3", _F2, "Todas as ocorrências foram testadas; troca '#P' por '#Q'.",
          "p_busca_teste leu o branco.", "Ao ler '#P': escreve '#Q' → f3_busca_condenada.")

_descreve("c_le", _SUB, "Lê o literal que começa na célula à direita de um delimitador: letra (positivo) ou '-' "
          "(negado).", "Depois que p_busca_teste, p_vai_barra ou f3_busca_condenada chegam ao delimitador.",
          "Letra x → c_carrega_+x. '-' → c_le_neg.")
_descreve("c_le_neg", _SUB, "Lê a letra de um literal negado.", "Após o '-'.", "Letra x → c_carrega_-x.")
_descreve("c_carrega_σx", _SUB, "Leva o literal de origem (sinal σ e letra x, guardados no estado) até o marcador.",
          "Após ler o literal de origem (c_le, c_le_neg, p_esq_x).", "Ao ler o marcador → c_varre_σx.")
_descreve("c_varre_σx", _SUB, "Varre a fita para a direita procurando ocorrências do literal complementar "
          "(sinal oposto a σ, letra x).", "Logo após o marcador, ou depois de disparar uma ocorrência.",
          "Delimitador → c_mira_σx. Branco → c_volta_fim.")
_descreve("c_mira_σx", _SUB, "Olha o 1º símbolo do literal depois do delimitador. Se σ = '-', o complemento é a "
          "letra x sem '-'; se σ = '+', o complemento começa com '-'.", "Após c_varre_σx ler um delimitador.",
          "σ = '-': letra x → c_dispara_-x; outro símbolo → c_varre_-x. "
          "σ = '+': '-' → c_mira2_x; letra → c_varre_+x.")
_descreve("c_mira2_x", _SUB, "Lê a letra depois do '-' e compara com x.", "Após c_mira_+x ler '-'.",
          "Letra x → c_volta1_x. Outra letra → c_varre_+x.")
_descreve("c_volta1_x", _SUB, "Volta uma célula, do '-' para o delimitador.",
          "Complemento '-x' encontrado.", "'-' → c_dispara_+x.")
_descreve("c_dispara_σx", _SUB, "Marca o delimitador como disparado: a propagação 'f' é escrita se ainda neutra "
          "('e' e 'f' ficam como estão).", "Complemento encontrado, cabeça sobre o delimitador.",
          "Escreve o delimitador disparado e segue → c_varre_σx.")
_descreve("c_volta_fim", _SUB, "Fim da varredura; volta ao marcador.", "c_varre_σx leu o branco.",
          "'#P' → p_busca_disparada. '#Q' → f3_confere.")

_descreve("f3_busca_condenada", _F3, "Procura a próxima ocorrência condenada (delimitador com teste 'd').",
          "Após p_inicia_fase3 ou f3_baixa.", "Condenada → c_le. Branco → q_aceita.")
_descreve("f3_confere", _F3, "Varre a fita após a sub-rotina, apagando disparos de ocorrências não condenadas; "
          "um disparo numa ocorrência condenada significa que ℓ e ¬ℓ são ambos condenados.",
          "Retorno da sub-rotina com marcador '#Q'.",
          "Delimitador condenado e disparado → q_rejeita. Branco → f3_volta.")
_descreve("f3_volta", _F3, "Volta ao marcador.", "Fim da conferência sem contradição.",
          "Ao ler '#Q' → f3_baixa.")
_descreve("f3_baixa", _F3, "Troca a condenada já conferida (a primeira 'd') por 'n'.", "Após voltar ao marcador.",
          "→ f3_busca_condenada.")

_descreve(Q_ACEITA, _FIM, "Estado de aceitação (único elemento de F). Não tem transições.",
          "f3_busca_condenada leu o branco: nenhuma contradição.", "A máquina para e aceita.")
_descreve(Q_REJEITA, _FIM, "Estado de rejeição. Não pertence a F e não tem transições.",
          "Entrada malformada (fase 1) ou ℓ e ¬ℓ condenados (fase 3).", "A máquina para e rejeita.")

_FAMILIA_DE: Dict[Estado, Estado] = {}


def _expande_estados() -> Tuple[Estado, ...]:
    """Q completo, expandindo os estados parametrizados por (σ, x) e por x."""
    estados: List[Estado] = []
    for nome in DESCRICAO_ESTADOS:
        if nome.endswith("_σx"):
            novos = [nome[:-2] + s + x for s in SINAIS for x in LETRAS]
        elif nome.endswith("_x"):
            novos = [nome[:-1] + x for x in LETRAS]
        else:
            novos = [nome]
        for e in novos:
            _FAMILIA_DE[e] = nome
        estados += novos
    return tuple(estados)


Q: Tuple[Estado, ...] = _expande_estados()
# %% Função de transição δ


# ---------------------------------------------------------------------------
# δ — construída a partir de regras (cada regra = um estado + uma classe de símbolos)
# ---------------------------------------------------------------------------
Escrita = Union[None, Simbolo, Callable[[Simbolo], Simbolo]]


class Regra:
    """Uma linha da tabela compacta de δ: vale para todos os símbolos da classe."""

    def __init__(self, estado, classe, simbolos, proximo, escrita_desc, movimento, rotulo_simbolos=None):
        self.estado = estado
        self.classe = classe
        self.simbolos = tuple(simbolos)
        self.proximo = proximo
        self.escrita_desc = escrita_desc
        self.movimento = movimento
        self.rotulo_simbolos = rotulo_simbolos


class _Construtor:
    def __init__(self) -> None:
        self.delta: Delta = {}
        self.regras: List[Regra] = []
        self._vistas: set = set()

    def regra(self, estado: Estado, simbolos: Iterable[Simbolo], proximo: Union[Estado, Callable[[Simbolo], Estado]],
              movimento: Movimento, escrita: Escrita = None, classe: str = "", escrita_desc: str = "mantém",
              rotulo_estado: Optional[str] = None, rotulo_proximo: Optional[str] = None,
              rotulo_simbolos: Optional[str] = None) -> None:
        """
        Acrescenta δ(estado, x) = (proximo, escrita, movimento) para cada x em `simbolos`.
        Os rótulos servem só à tabela compacta: uma regra de uma família parametrizada
        (por exemplo, a mesma regra para as 52 combinações de σ e x) aparece uma única vez.
        """
        simbolos = tuple(simbolos)
        if not simbolos:
            return
        for x in simbolos:
            y = x if escrita is None else (escrita(x) if callable(escrita) else escrita)
            p = proximo(x) if callable(proximo) else proximo
            chave = (estado, x)
            if chave in self.delta:
                raise ValueError(f"Transição duplicada para {chave}")
            self.delta[chave] = (p, y, movimento)
        r_estado = rotulo_estado or estado
        r_proximo = rotulo_proximo or (proximo if isinstance(proximo, str) else "?")
        chave_regra = (r_estado, rotulo_simbolos or simbolos, r_proximo, movimento, escrita_desc)
        if chave_regra not in self._vistas:
            self._vistas.add(chave_regra)
            self.regras.append(Regra(r_estado, classe or " ".join(simbolos), simbolos, r_proximo, escrita_desc,
                                     movimento, rotulo_simbolos))

    def demais(self, estado: Estado, universo: Iterable[Simbolo], proximo: Estado, movimento: Movimento,
               classe: str, escrita: Escrita = None, escrita_desc: str = "mantém",
               rotulo_estado: Optional[str] = None, rotulo_proximo: Optional[str] = None) -> None:
        """Regra para todos os símbolos de `universo` ainda sem transição em `estado`."""
        resto = [x for x in universo if (estado, x) not in self.delta]
        self.regra(estado, resto, proximo, movimento, escrita, classe, escrita_desc,
                   rotulo_estado, rotulo_proximo, rotulo_simbolos=classe if rotulo_estado else None)


def _com_prop(prop: str) -> Callable[[Simbolo], Simbolo]:
    def f(x: Simbolo) -> Simbolo:
        b, t, _ = partes_delim(x)
        return delimitador(b, t, prop)
    return f


def _dispara(x: Simbolo) -> Simbolo:
    """Delimitador disparado: escreve 'f' se a propagação ainda era neutra ('f' e 'e' ficam como estão)."""
    b, t, p = partes_delim(x)
    return delimitador(b, t, p or "f")


def _condena(x: Simbolo) -> Simbolo:
    return x[0] + "d"


def _nao_condena(x: Simbolo) -> Simbolo:
    return x[0] + "n"


def _com_teste(teste: str) -> Callable[[Simbolo], Simbolo]:
    def f(x: Simbolo) -> Simbolo:
        b, _, p = partes_delim(x)
        return delimitador(b, teste, p)
    return f


def construir() -> Tuple[Delta, List[Regra]]:
    """Constrói δ e a lista de regras compactas que a descrevem."""
    c = _Construtor()
    R, L = "R", "L"
    entrada_e_branco = SIGMA + (BRANCO,)
    sem_prop = delims(prop=[""])
    com_prop_fe = delims(prop=["f", "e"])

    # ---------------- Fase 1: validação (autômato da Etapa 2, Seção 3.5) ----------------
    validacao = [
        ("q0", [(("(",), "v1")]),
        ("v1", [((NEGACAO,), "v2"), (LETRAS, "v3")]),
        ("v2", [(LETRAS, "v3")]),
        ("v3", [(("|",), "v4")]),
        ("v4", [((NEGACAO,), "v5"), (LETRAS, "v6")]),
        ("v5", [(LETRAS, "v6")]),
        ("v6", [((FECHA,), "v7")]),
        ("v7", [(("(",), "v1")]),
    ]
    for estado, casos in validacao:
        for simbolos, prox in casos:
            c.regra(estado, simbolos, prox, R, classe="letra a–z" if simbolos == LETRAS else "")
    c.regra("v7", [BRANCO], "v_retorna", L, classe="B (fim da entrada)")
    for estado, _ in validacao:
        c.demais(estado, entrada_e_branco, Q_REJEITA, R, classe="qualquer outro símbolo de Σ ∪ {B}")
    c.regra("v_retorna", SIGMA, "v_retorna", L, classe="Σ")
    c.regra("v_retorna", [BRANCO], "p_busca_teste", R, escrita=MARCADOR_FASE2,
            classe="B (antes da entrada)", escrita_desc="#P")

    # ---------------- Fase 2: laço de partidas ----------------
    c.regra("p_busca_teste", ["(", "|"], "c_le", R, classe="delimitador não testado")
    c.regra("p_busca_teste", [BRANCO], "p_inicia_fase3", L, classe="B")
    c.demais("p_busca_teste", INTERNOS, "p_busca_teste", R, classe="demais símbolos")
    c.regra("p_inicia_fase3", [MARCADOR_FASE2], "f3_busca_condenada", R, escrita=MARCADOR_FASE3,
            classe="#P", escrita_desc="#Q")
    c.demais("p_inicia_fase3", INTERNOS, "p_inicia_fase3", L, classe="demais símbolos")

    # ---------------- Sub-rotina: lê a origem e dispara as ocorrências do complemento ----------------
    # Leitura do literal que começa à direita de um delimitador (também usada nas fases 2 e 3)
    c.regra("c_le", LETRAS, lambda x: "c_carrega_+" + x, L, classe="letra x (literal positivo)",
            rotulo_proximo="c_carrega_+x", rotulo_simbolos="letra x")
    c.regra("c_le", [NEGACAO], "c_le_neg", R, classe="'-' (literal negado)")
    c.regra("c_le_neg", LETRAS, lambda x: "c_carrega_-" + x, L, classe="letra x",
            rotulo_proximo="c_carrega_-x", rotulo_simbolos="letra x")

    for s in SINAIS:
        for x in LETRAS:
            sx = s + x
            carrega, varre, mira, dispara = (f"c_carrega_{sx}", f"c_varre_{sx}", f"c_mira_{sx}", f"c_dispara_{sx}")
            c.regra(carrega, MARCADORES, varre, R, classe="marcador",
                    rotulo_estado="c_carrega_σx", rotulo_proximo="c_varre_σx")
            c.demais(carrega, INTERNOS, carrega, L, classe="demais símbolos",
                     rotulo_estado="c_carrega_σx", rotulo_proximo="c_carrega_σx")

            c.regra(varre, DELIMITADORES, mira, R, classe="delimitador (qualquer marca)",
                    rotulo_estado="c_varre_σx", rotulo_proximo="c_mira_σx", rotulo_simbolos="delimitador (qualquer marca)")
            c.regra(varre, [BRANCO], "c_volta_fim", L, classe="B", rotulo_estado="c_varre_σx")
            c.demais(varre, INTERNOS, varre, R, classe="letra, '-' ou ')'",
                     rotulo_estado="c_varre_σx", rotulo_proximo="c_varre_σx")

            if s == "-":     # origem negativa: o complemento é a letra x sem '-'
                c.regra(mira, [x], dispara, L, classe="letra x (complemento encontrado)",
                        rotulo_estado="c_mira_σx", rotulo_proximo="c_dispara_-x", rotulo_simbolos="σ = '-': letra x")
                c.demais(mira, LETRAS + (NEGACAO,), varre, R, classe="σ = '-': outra letra ou '-'",
                         rotulo_estado="c_mira_σx", rotulo_proximo="c_varre_-x")
            else:            # origem positiva: o complemento é '-x'
                c.regra(mira, [NEGACAO], "c_mira2_" + x, R, classe="σ = '+': '-'",
                        rotulo_estado="c_mira_σx", rotulo_proximo="c_mira2_x", rotulo_simbolos="σ = '+': '-'")
                c.regra(mira, LETRAS, varre, R, classe="σ = '+': letra (literal positivo)",
                        rotulo_estado="c_mira_σx", rotulo_proximo="c_varre_+x", rotulo_simbolos="σ = '+': letra")

            c.regra(dispara, DELIMITADORES, varre, R, escrita=_dispara, classe="delimitador (qualquer marca)",
                    escrita_desc="propagação 'f' (se neutra)", rotulo_estado="c_dispara_σx",
                    rotulo_proximo="c_varre_σx")

    for x in LETRAS:
        mira2, volta1 = "c_mira2_" + x, "c_volta1_" + x
        c.regra(mira2, [x], volta1, L, classe="letra x (complemento encontrado)",
                rotulo_estado="c_mira2_x", rotulo_proximo="c_volta1_x", rotulo_simbolos="letra x")
        c.demais(mira2, LETRAS, "c_varre_+" + x, R, classe="outra letra",
                 rotulo_estado="c_mira2_x", rotulo_proximo="c_varre_+x")
        c.regra(volta1, [NEGACAO], "c_dispara_+" + x, L, classe="'-'",
                rotulo_estado="c_volta1_x", rotulo_proximo="c_dispara_+x")

    c.regra("c_volta_fim", [MARCADOR_FASE2], "p_busca_disparada", R, classe="#P (retorno à fase 2)")
    c.regra("c_volta_fim", [MARCADOR_FASE3], "f3_confere", R, classe="#Q (retorno à fase 3)")
    c.demais("c_volta_fim", INTERNOS, "c_volta_fim", L, classe="demais símbolos")

    # ---------------- Fase 2: propagação até o ponto fixo ----------------
    c.regra("p_busca_disparada", delims("(", prop=["f"]), "p_vai_barra", R, escrita=_com_prop("e"),
            classe="'(' disparado ('f')", escrita_desc="propagação 'e'")
    c.regra("p_busca_disparada", delims("|", prop=["f"]), "p_parceira_esq", L, escrita=_com_prop("e"),
            classe="'|' disparado ('f')", escrita_desc="propagação 'e'")
    c.regra("p_busca_disparada", [BRANCO], "p_fim_volta", L, classe="B (ponto fixo)")
    c.demais("p_busca_disparada", INTERNOS, "p_busca_disparada", R, classe="demais símbolos")

    c.regra("p_vai_barra", DELIM_BARRA, "c_le", R, classe="'|' (qualquer marca)")
    c.regra("p_vai_barra", LETRAS + (NEGACAO,), "p_vai_barra", R, classe="letra ou '-'")

    c.regra("p_parceira_esq", LETRAS, lambda x: "p_esq_" + x, L, classe="letra x",
            rotulo_proximo="p_esq_x", rotulo_simbolos="letra x")
    for x in LETRAS:
        q = "p_esq_" + x
        c.regra(q, [NEGACAO], f"c_carrega_-{x}", L, classe="'-' (literal negado)",
                rotulo_estado="p_esq_x", rotulo_proximo="c_carrega_-x")
        c.regra(q, DELIM_ABRE, f"c_carrega_+{x}", L, classe="'(' (literal positivo)",
                rotulo_estado="p_esq_x", rotulo_proximo="c_carrega_+x")

    c.regra("p_fim_volta", [MARCADOR_FASE2], "p_fim_busca", R, classe="#P")
    c.demais("p_fim_volta", INTERNOS, "p_fim_volta", L, classe="demais símbolos")

    c.regra("p_fim_busca", delims(teste=[""], prop=["f", "e"]), "p_limpa_dir", R, escrita=_condena,
            classe="partida disparada ('f' ou 'e')", escrita_desc="'(d' ou '|d' (condenada)")
    c.regra("p_fim_busca", delims(teste=[""], prop=[""]), "p_limpa_dir", R, escrita=_nao_condena,
            classe="partida neutra", escrita_desc="'(n' ou '|n' (não condenada)")
    c.demais("p_fim_busca", INTERNOS, "p_fim_busca", R, classe="demais símbolos")

    for estado, mov, fim, prox in (("p_limpa_dir", R, BRANCO, "p_limpa_esq"),
                                   ("p_limpa_esq", L, MARCADOR_FASE2, "p_busca_teste")):
        c.regra(estado, com_prop_fe, estado, mov, escrita=_com_prop(""),
                classe="delimitador disparado ou expandido", escrita_desc="propagação neutra")
        c.regra(estado, [fim], prox, L if fim == BRANCO else R, classe=fim)
        c.demais(estado, INTERNOS, estado, mov, classe="demais símbolos")

    # ---------------- Fase 3: conferência dos pares condenados ----------------
    c.regra("f3_busca_condenada", delims(teste=["d"], prop=[""]), "c_le", R, classe="delimitador condenado")
    c.regra("f3_busca_condenada", [BRANCO], Q_ACEITA, R, classe="B (nenhuma contradição)")
    c.demais("f3_busca_condenada", INTERNOS, "f3_busca_condenada", R, classe="demais símbolos")

    c.regra("f3_confere", delims(teste=["d"], prop=["f"]), Q_REJEITA, R,
            classe="delimitador condenado e disparado (ℓ e ¬ℓ condenados)")
    c.regra("f3_confere", delims(teste=["", "n"], prop=["f"]), "f3_confere", R, escrita=_com_prop(""),
            classe="delimitador não condenado e disparado", escrita_desc="propagação neutra")
    c.regra("f3_confere", [BRANCO], "f3_volta", L, classe="B")
    c.demais("f3_confere", INTERNOS, "f3_confere", R, classe="demais símbolos")

    c.regra("f3_volta", [MARCADOR_FASE3], "f3_baixa", R, classe="#Q")
    c.demais("f3_volta", INTERNOS, "f3_volta", L, classe="demais símbolos")

    c.regra("f3_baixa", delims(teste=["d"], prop=[""]), "f3_busca_condenada", R, escrita=_com_teste("n"),
            classe="'(d' ou '|d'", escrita_desc="'(n' ou '|n'")
    c.demais("f3_baixa", INTERNOS, "f3_baixa", R, classe="demais símbolos")

    return c.delta, c.regras


DELTA, REGRAS = construir()
# %% Verificação estrutural da 7-upla


# ---------------------------------------------------------------------------
# Verificação estrutural da 7-upla
# ---------------------------------------------------------------------------
def verificar_estrutura(delta: Delta = DELTA) -> List[str]:
    """Confere propriedades formais de M. Retorna a lista de problemas (vazia se tudo certo)."""
    problemas: List[str] = []
    estados, gamma = set(Q), set(GAMMA)
    if not set(SIGMA) <= gamma:
        problemas.append("Σ não está contido em Γ")
    if BRANCO in SIGMA or BRANCO not in gamma:
        problemas.append("B deve pertencer a Γ \\ Σ")
    if Q0 not in estados or not F <= estados:
        problemas.append("q0 e F devem pertencer a Q")
    for (q, x), (p, y, d) in delta.items():
        if q not in estados or p not in estados:
            problemas.append(f"estado fora de Q em δ({q}, {x})")
        if x not in gamma or y not in gamma:
            problemas.append(f"símbolo fora de Γ em δ({q}, {x})")
        if d not in ("L", "R"):
            problemas.append(f"movimento inválido em δ({q}, {x})")
        if q in (Q_ACEITA, Q_REJEITA):
            problemas.append(f"estado de parada com transição: δ({q}, {x})")
    usados = {q for q, _ in delta} | {p for p, _, _ in delta.values()}
    for q in estados - usados:
        problemas.append(f"estado {q} não aparece em δ")
    # Na fase 1, toda combinação (estado, símbolo de Σ ∪ {B}) deve ter transição:
    for q in ("q0", "v1", "v2", "v3", "v4", "v5", "v6", "v7"):
        for x in SIGMA + (BRANCO,):
            if (q, x) not in delta:
                problemas.append(f"fase 1 incompleta: falta δ({q}, {x})")
    return problemas


def resumo() -> str:
    return (f"|Q| = {len(Q)} estados, |Σ| = {len(SIGMA)}, |Γ| = {len(GAMMA)}, "
            f"|δ| = {len(DELTA)} transições, {len(REGRAS)} regras compactas")
# %% Apresentação: tabelas e diagrama gerados da 7-upla


# ---------------------------------------------------------------------------
# Apresentação: tabelas geradas a partir das próprias estruturas de M
# ---------------------------------------------------------------------------
def familia(estado: Estado) -> Estado:
    """Nome do estado na tabela de descrições (c_carrega_+a → c_carrega_σx, p_esq_a → p_esq_x)."""
    return _FAMILIA_DE[estado]


_NOMES_PROP = {"": "neutra", "f": "disparada", "e": "disparada e expandida"}
_NOMES_TESTE = {"": "não testada", "n": "testada, não condenada", "d": "condenada"}


def significado(x: Simbolo) -> str:
    """Significado de um símbolo de Γ."""
    if x == BRANCO:
        return "branco B (fora de Σ)"
    if x == MARCADOR_FASE2:
        return "marcador do início da fita durante a fase 2"
    if x == MARCADOR_FASE3:
        return "marcador do início da fita durante a fase 3"
    if x in LETRAS:
        return "variável (letra a–z)"
    if x == NEGACAO:
        return "negação: o literal seguinte é ¬x"
    if x == FECHA:
        return "fim de cláusula"
    base, teste, prop = partes_delim(x)
    qual = "início de cláusula (antes do 1º literal)" if base == "(" else "separador (antes do 2º literal)"
    return f"{qual}; ocorrência {_NOMES_TESTE[teste]}; propagação {_NOMES_PROP[prop]}"


def _md(x: str) -> str:
    """Símbolo como código Markdown, com a barra vertical escapada para tabelas."""
    return "`" + x.replace("|", "\\|") + "`"


def _texto_md(texto: str) -> str:
    """Texto livre dentro de célula de tabela Markdown."""
    return texto.replace("|", "\\|")


def tabela_gamma_markdown() -> str:
    """Tabela de Γ; as 26 letras aparecem numa só linha."""
    linhas = ["| Símbolo | ∈ Σ? | Significado |", "|---|---|---|"]
    for x in GAMMA:
        if x in LETRAS and x != LETRAS[0]:
            continue
        rotulo = f"{_md(LETRAS[0])} … {_md(LETRAS[-1])}" if x == LETRAS[0] else _md(x)
        linhas.append(f"| {rotulo} | {'sim' if x in SIGMA else 'não'} | {significado(x)} |")
    return "\n".join(linhas)


def tabela_estados_markdown() -> str:
    linhas = ["| Estado | Fase | Finalidade | Quando é acessado | Quando sai (transição) |",
              "|---|---|---|---|---|"]
    for nome, (fase, fin, acesso, saida) in DESCRICAO_ESTADOS.items():
        linhas.append(f"| `{nome}` | {fase} | {_texto_md(fin)} | {_texto_md(acesso)} | {_texto_md(saida)} |")
    return "\n".join(linhas)


def tabela_regras_markdown() -> str:
    """Tabela compacta de δ: uma linha por regra (estado + classe de símbolos)."""
    linhas = ["| Estado atual | Símbolo lido | Símbolo escrito | Mov. | Próximo estado |",
              "|---|---|---|---|---|"]
    for r in REGRAS:
        if r.rotulo_simbolos:
            lidos = _texto_md(r.rotulo_simbolos)
        elif len(r.simbolos) <= 6:
            lidos = " ".join(_md(x) for x in r.simbolos)
            redundante = r.classe in (" ".join(r.simbolos), f"'{r.simbolos[0]}'")
            if r.classe and not redundante:
                lidos = f"{_texto_md(r.classe)}: {lidos}"
        else:
            lidos = f"{_texto_md(r.classe)} ({len(r.simbolos)} símbolos)"
        m = re.fullmatch(r"'([^']+)'(.*)", r.escrita_desc)
        if m:  # símbolo fixo, por exemplo "'#Q'"
            escrita = _md(m.group(1)) + _texto_md(m.group(2))
        elif r.escrita_desc in GAMMA:
            escrita = _md(r.escrita_desc)
        else:
            escrita = _texto_md(r.escrita_desc)
        linhas.append(f"| `{r.estado}` | {lidos} | {escrita} | {r.movimento} | `{r.proximo}` |")
    return "\n".join(linhas)


def linhas_delta() -> List[Tuple[Estado, Simbolo, Simbolo, Movimento, Estado]]:
    """δ completa, uma linha por par (estado, símbolo): (q, lido, escrito, mov, próximo)."""
    return [(q, x, y, d, p) for (q, x), (p, y, d) in DELTA.items()]


def exportar_csv(caminho: str) -> None:
    import csv
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["estado_atual", "simbolo_lido", "simbolo_escrito", "movimento", "proximo_estado"])
        w.writerows(linhas_delta())


def arestas_por_familia() -> List[Tuple[Estado, Estado]]:
    """Arestas do diagrama de estados: pares (família de q, família de p) com q e p em famílias diferentes."""
    return sorted({(familia(q), familia(p)) for (q, _), (p, _, _) in DELTA.items() if familia(q) != familia(p)})


def diagrama_mermaid() -> str:
    """Diagrama de estados (Mermaid) gerado de δ: um nó por família de estados, uma aresta por par de famílias."""
    def ident(q: str) -> str:
        return q.replace("σ", "S")

    fases: Dict[str, List[Estado]] = {}
    for nome, (fase, *_) in DESCRICAO_ESTADOS.items():
        fases.setdefault(fase, []).append(nome)
    linhas = ["flowchart LR"]
    for i, (fase, nomes) in enumerate(fases.items()):
        linhas.append(f'  subgraph F{i}["{fase}"]')
        for q in nomes:
            linhas.append(f'    {ident(q)}["{q}"]')
        linhas.append("  end")
    for q, p in arestas_por_familia():
        linhas.append(f"  {ident(q)} --> {ident(p)}")
    return "\n".join(linhas)


if __name__ == "__main__":
    print(resumo())
    problemas = verificar_estrutura()
    print("Verificação estrutural:", "OK" if not problemas else problemas)
