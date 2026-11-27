"""
delta_l2sat.py — Definição formal da Máquina de Turing que decide L2SAT.

Este módulo É a 7-upla  M = (Q, Σ, Γ, δ, q0, B, F)  escrita como dados Python.
As tabelas do relatório (docs/etapa3_definicao_formal.md e notebook) são
geradas a partir das estruturas daqui, de modo que a definição apresentada e a
máquina executada são, por construção, a mesma.

Visão geral (detalhes em docs/etapa3_definicao_formal.md):

  Fase 1  (q0, v1..v7, v_retorna)   valida a sintaxe da entrada e escreve o
                                    marcador de início '#P' à esquerda dela;
  Fase 2  (p_*)                     para cada ocorrência de literal ℓ, propaga
                                    marcas de "disparo" e decide se ℓ ⇝ ¬ℓ
                                    (ocorrência condenada);
  Sub-rotina (c_*)                  dispara todas as ocorrências cujo literal é
                                    o complemento do literal da ocorrência de
                                    origem (comparação de nomes em paralelo);
  Fase 3  (f3_*)                    rejeita se houver condenadas de ℓ e de ¬ℓ;
                                    caso contrário, aceita.

Convenção de símbolos de Γ:
  * sinal de literal: sinal + propagação + papel, por exemplo '+', '-fs', '+ec'
      propagação: ''  neutra | 'f' disparada | 'e' disparada e expandida
      papel:      ''  neutro | 's' origem    | 'c' candidata
  * delimitador que precede cada ocorrência ('(' para o 1º literal, '|' para o
    2º), com a situação do teste da ocorrência:
      ''  não testada | 'n' testada e não condenada | 'd' condenada
  * bits: '0', '1' (não comparados) e '0*', '1*' (já comparados)
  * marcadores de início de fita: '#P' (fase 2) e '#Q' (fase 3)
  * branco: '_'
"""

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

SIGMA: Tuple[Simbolo, ...] = ("(", ")", "|", "+", "-", "0", "1")

SINAIS = ("+", "-")
PROPAGACOES = ("", "f", "e")    # neutra, disparada, disparada e expandida
PAPEIS = ("", "s", "c")         # neutro, origem, candidata
TESTES = ("", "n", "d")         # não testada, testada (não condenada), condenada

BITS = ("0", "1")
BITS_MARCADOS = ("0*", "1*")
TODOS_BITS = BITS + BITS_MARCADOS
FECHA = ")"


def sinal(s: str, propagacao: str = "", papel: str = "") -> Simbolo:
    """Monta o símbolo da célula de sinal, por exemplo sinal('+', 'f', 'c') = '+fc'."""
    return s + propagacao + papel


def partes_sinal(x: Simbolo) -> Tuple[str, str, str]:
    """Decompõe um símbolo de sinal em (sinal, propagação, papel)."""
    resto = x[1:]
    prop = resto[0] if resto[:1] in ("f", "e") else ""
    return x[0], prop, resto[len(prop):]


def eh_sinal(x: Simbolo) -> bool:
    return x[:1] in SINAIS


def abre(teste: str = "") -> Simbolo:
    return "(" + teste


def barra(teste: str = "") -> Simbolo:
    return "|" + teste


SIMBOLOS_SINAL = tuple(sinal(s, p, r) for s in SINAIS for p in PROPAGACOES for r in PAPEIS)
DELIM_ABRE = tuple(abre(t) for t in TESTES)
DELIM_BARRA = tuple(barra(t) for t in TESTES)
DELIMITADORES = DELIM_ABRE + DELIM_BARRA

GAMMA: Tuple[Simbolo, ...] = (
    DELIM_ABRE + DELIM_BARRA + (FECHA,) + SIMBOLOS_SINAL + TODOS_BITS + MARCADORES + (BRANCO,)
)

# Classes auxiliares de símbolos
INTERNOS = tuple(x for x in GAMMA if x not in MARCADORES and x != BRANCO)
# Fora da sub-rotina não há papéis (s/c) nem bits marcados:
LIVRES = DELIMITADORES + (FECHA,) + tuple(sinal(s, p) for s in SINAIS for p in PROPAGACOES) + BITS


def sinais_com(s: Optional[str] = None, prop: Optional[Iterable[str]] = None,
               papel: Optional[Iterable[str]] = None) -> Tuple[Simbolo, ...]:
    """Seleciona símbolos de sinal por sinal, propagação e papel."""
    props = PROPAGACOES if prop is None else tuple(prop)
    papeis = PAPEIS if papel is None else tuple(papel)
    ss = SINAIS if s is None else (s,)
    return tuple(sinal(a, p, r) for a in ss for p in props for r in papeis)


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

# Descrição de cada estado: (fase, finalidade, quando é acessado, quando sai)
DESCRICAO_ESTADOS: Dict[Estado, Tuple[str, str, str, str]] = {}


def _descreve(estado: str, fase: str, finalidade: str, acesso: str, saida: str) -> None:
    DESCRICAO_ESTADOS[estado] = (fase, finalidade, acesso, saida)


_F1, _F2, _SUB, _F3, _FIM = ("1 Validação", "2 Propagação", "Sub-rotina", "3 Conferência", "Parada")

_descreve("q0", _F1, "Estado inicial; espera o '(' da primeira cláusula.",
          "Início da computação, cabeça na primeira célula da entrada.",
          "'(' → v1. Qualquer outro símbolo, ou branco (entrada vazia) → q_rejeita.")
_descreve("v1", _F1, "Espera o sinal do 1º literal.", "Após ler '('.",
          "'+' ou '-' → v2. Outro → q_rejeita.")
_descreve("v2", _F1, "Espera o 1º bit do nome do 1º literal.", "Após o sinal.",
          "'0' ou '1' → v3. Outro (nome vazio) → q_rejeita.")
_descreve("v3", _F1, "Lê o restante do nome do 1º literal.", "Após o 1º bit.",
          "Bit → v3. '|' → v4. Outro → q_rejeita.")
_descreve("v4", _F1, "Espera o sinal do 2º literal.", "Após '|'.",
          "'+' ou '-' → v5. Outro → q_rejeita.")
_descreve("v5", _F1, "Espera o 1º bit do nome do 2º literal.", "Após o sinal.",
          "'0' ou '1' → v6. Outro → q_rejeita.")
_descreve("v6", _F1, "Lê o restante do nome do 2º literal.", "Após o 1º bit.",
          "Bit → v6. ')' → v7. Outro → q_rejeita.")
_descreve("v7", _F1, "Cláusula completa (estado final do autômato de validação).", "Após ')'.",
          "'(' → v1. Branco → v_retorna (entrada bem formada). Outro → q_rejeita.")
_descreve("v_retorna", _F1, "Volta ao início e escreve o marcador '#P' no branco à esquerda da entrada.",
          "Entrada bem formada (v7 leu o branco final).",
          "Ao ler o branco à esquerda: escreve '#P' → p_busca_teste.")

_descreve("p_busca_teste", _F2, "Procura a próxima ocorrência não testada (delimitador '(' ou '|' sem marca).",
          "Após escrever '#P' ou após limpar as marcas de uma partida.",
          "Delimitador não testado → p_marca_partida. Branco → p_inicia_fase3.")
_descreve("p_marca_partida", _F2, "Marca a ocorrência de partida como origem e chama a sub-rotina.",
          "Sobre o sinal da ocorrência de partida.", "Escreve o papel 's' → c_volta_σ.")
_descreve("p_busca_disparada", _F2, "Procura ocorrência disparada e ainda não expandida (propagação 'f').",
          "Retorno da sub-rotina com marcador '#P'.",
          "Encontrou → marca 'e' (expandida) → p_qual_literal. Branco → p_fim_volta (ponto fixo).")
_descreve("p_qual_literal", _F2, "Lê o delimitador à esquerda para saber se a expandida é o 1º ou o 2º literal.",
          "Logo após marcar uma ocorrência como expandida.",
          "'(' → p_vai_barra (parceira à direita). '|' → p_parceira_esq (parceira à esquerda).")
_descreve("p_vai_barra", _F2, "Anda para a direita até a '|' da cláusula.", "A expandida é o 1º literal.",
          "Ao ler '|' → p_parceira_dir.")
_descreve("p_parceira_dir", _F2, "Marca o sinal do 2º literal (parceira) como origem.", "Logo após a '|'.",
          "Escreve o papel 's' → c_volta_σ.")
_descreve("p_parceira_esq", _F2, "Anda à esquerda sobre o nome do 1º literal e o marca como origem.",
          "A expandida é o 2º literal.", "Ao ler o sinal: escreve o papel 's' → c_volta_σ.")
_descreve("p_fim_volta", _F2, "Ponto fixo atingido; volta ao marcador.", "p_busca_disparada leu o branco.",
          "Ao ler '#P' → p_fim_busca.")
_descreve("p_fim_busca", _F2, "Procura a ocorrência de partida (primeiro delimitador não testado).",
          "Após voltar ao marcador.", "Delimitador não testado → p_fim_le.")
_descreve("p_fim_le", _F2, "Lê a propagação da ocorrência de partida: disparada significa ℓ ⇝ ¬ℓ.",
          "Sobre o sinal da partida.", "Disparada ('f' ou 'e') → p_condena. Neutra → p_nao_condena.")
_descreve("p_condena", _F2, "Grava 'd' (condenada) no delimitador da partida.", "Partida disparada.",
          "→ p_limpa_dir.")
_descreve("p_nao_condena", _F2, "Grava 'n' (testada, não condenada) no delimitador da partida.",
          "Partida não disparada.", "→ p_limpa_dir.")
_descreve("p_limpa_dir", _F2, "Apaga as marcas de propagação à direita.", "Após gravar o resultado da partida.",
          "Ao ler o branco → p_limpa_esq.")
_descreve("p_limpa_esq", _F2, "Apaga as marcas de propagação à esquerda.", "Após p_limpa_dir.",
          "Ao ler '#P' → p_busca_teste.")
_descreve("p_inicia_fase3", _F2, "Todas as ocorrências foram testadas; troca '#P' por '#Q'.",
          "p_busca_teste leu o branco.", "Ao ler '#P': escreve '#Q' → f3_busca_condenada.")

_descreve("c_volta_σ", _SUB, "Leva o sinal σ da origem até o marcador (σ ∈ {+, -}).",
          "Após marcar uma origem (p_marca_partida, p_parceira_*, f3_marca_origem).",
          "Ao ler o marcador → c_candidatas_σ.")
_descreve("c_candidatas_σ", _SUB, "Varre a fita marcando como candidatas ('c') as ocorrências de sinal oposto a σ.",
          "Logo após o marcador.", "Ao ler o branco → c_busca_origem.")
_descreve("c_busca_origem", _SUB, "Anda à esquerda até o sinal da origem.",
          "Após marcar candidatas ou após uma varredura de comparação.", "Ao ler a origem → c_bit_origem.")
_descreve("c_bit_origem", _SUB, "Procura o próximo bit ainda não comparado do nome da origem.",
          "Logo à direita do sinal da origem.",
          "Bit β: marca-o → c_leva_β. Fim do nome → c_fim_origem.")
_descreve("c_leva_β", _SUB, "Leva o bit β (guardado no estado) até o marcador.", "Após marcar um bit da origem.",
          "Ao ler o marcador → c_varre_β.")
_descreve("c_varre_β", _SUB, "Varre a fita procurando candidatas.", "Após c_leva_β, c_compara_β ou c_descarta_β.",
          "Candidata → c_compara_β. Branco → c_busca_origem.")
_descreve("c_compara_β", _SUB, "Compara o 1º bit não comparado da candidata com β.",
          "Logo à direita do sinal de uma candidata.",
          "Igual: marca → c_varre_β. Diferente ou nome esgotado → c_descarta_β.")
_descreve("c_descarta_β", _SUB, "Volta ao sinal da candidata e retira seu papel de candidata.",
          "Candidata com nome diferente.", "Ao ler o sinal → c_varre_β.")
_descreve("c_fim_origem", _SUB, "O nome da origem acabou; volta ao marcador.", "c_bit_origem leu um delimitador.",
          "Ao ler o marcador → c_varre_final.")
_descreve("c_varre_final", _SUB, "Varre a fita conferindo as candidatas restantes.", "Após c_fim_origem.",
          "Candidata → c_confere_final. Branco → c_aplica.")
_descreve("c_confere_final", _SUB, "Verifica se a candidata ainda tem bit não comparado (nome mais longo).",
          "Logo à direita do sinal de uma candidata.",
          "Bit não comparado → c_descarta_final. Delimitador → c_varre_final (sobrevivente).")
_descreve("c_descarta_final", _SUB, "Retira o papel de candidata de nome mais longo que o da origem.",
          "Após c_confere_final.", "Ao ler o sinal → c_varre_final.")
_descreve("c_aplica", _SUB, "Varre à esquerda: candidatas sobreviventes viram disparadas, a origem perde o papel e os bits são desmarcados.",
          "Após c_varre_final.", "'#P' → p_busca_disparada. '#Q' → f3_confere.")

_descreve("f3_busca_condenada", _F3, "Procura a próxima ocorrência condenada ('(d' ou '|d').",
          "Após p_inicia_fase3 ou f3_baixa.", "Condenada → f3_marca_origem. Branco → q_aceita.")
_descreve("f3_marca_origem", _F3, "Marca a condenada como origem e chama a sub-rotina.", "Sobre o sinal da condenada.",
          "Escreve o papel 's' → c_volta_σ.")
_descreve("f3_confere", _F3, "Varre a fita após a sub-rotina, apagando disparos de ocorrências não condenadas.",
          "Retorno da sub-rotina com marcador '#Q'.",
          "Delimitador condenado → f3_confere_d. Branco → f3_volta.")
_descreve("f3_confere_d", _F3, "A ocorrência atual é condenada: se estiver disparada, ℓ e ¬ℓ são ambos condenados.",
          "Após um delimitador condenado.",
          "Sinal disparado → q_rejeita. Delimitador não condenado → f3_confere. Branco → f3_volta.")
_descreve("f3_volta", _F3, "Volta ao marcador.", "Fim da conferência sem contradição.",
          "Ao ler '#Q' → f3_baixa.")
_descreve("f3_baixa", _F3, "Troca a condenada já conferida (a primeira 'd') por 'n'.", "Após voltar ao marcador.",
          "→ f3_busca_condenada.")

_descreve(Q_ACEITA, _FIM, "Estado de aceitação (único elemento de F). Não tem transições.",
          "f3_busca_condenada leu o branco: nenhuma contradição.", "A máquina para e aceita.")
_descreve(Q_REJEITA, _FIM, "Estado de rejeição. Não pertence a F e não tem transições.",
          "Entrada malformada (fase 1) ou ℓ e ¬ℓ condenados (fase 3).", "A máquina para e rejeita.")


def _expande_estados() -> Tuple[Estado, ...]:
    """Q completo, expandindo os estados parametrizados por σ e β."""
    estados: List[Estado] = []
    for nome in DESCRICAO_ESTADOS:
        if nome.endswith("_σ"):
            estados += [nome[:-1] + s for s in SINAIS]
        elif nome.endswith("_β"):
            estados += [nome[:-1] + b for b in BITS]
        else:
            estados.append(nome)
    return tuple(estados)


Q: Tuple[Estado, ...] = _expande_estados()
# %% Função de transição δ


# ---------------------------------------------------------------------------
# δ — construída a partir de regras (cada regra = um estado + uma classe de símbolos)
# ---------------------------------------------------------------------------
Escrita = Union[None, Simbolo, Callable[[Simbolo], Simbolo]]


class Regra:
    """Uma linha da tabela compacta de δ: vale para todos os símbolos da classe."""

    def __init__(self, estado, classe, simbolos, proximo, escrita_desc, movimento):
        self.estado = estado
        self.classe = classe
        self.simbolos = tuple(simbolos)
        self.proximo = proximo
        self.escrita_desc = escrita_desc
        self.movimento = movimento


class _Construtor:
    def __init__(self) -> None:
        self.delta: Delta = {}
        self.regras: List[Regra] = []

    def regra(self, estado: Estado, simbolos: Iterable[Simbolo], proximo: Estado, movimento: Movimento,
              escrita: Escrita = None, classe: str = "", escrita_desc: str = "mantém") -> None:
        simbolos = tuple(simbolos)
        if not simbolos:
            return
        for x in simbolos:
            if escrita is None:
                y = x
            elif callable(escrita):
                y = escrita(x)
            else:
                y = escrita
            chave = (estado, x)
            if chave in self.delta:
                raise ValueError(f"Transição duplicada para {chave}")
            self.delta[chave] = (proximo, y, movimento)
        self.regras.append(Regra(estado, classe or " ".join(simbolos), simbolos, proximo, escrita_desc, movimento))

    def demais(self, estado: Estado, universo: Iterable[Simbolo], proximo: Estado, movimento: Movimento,
               classe: str, escrita: Escrita = None, escrita_desc: str = "mantém") -> None:
        """Regra para todos os símbolos de `universo` ainda sem transição em `estado`."""
        resto = [x for x in universo if (estado, x) not in self.delta]
        self.regra(estado, resto, proximo, movimento, escrita, classe, escrita_desc)


def _com_papel(papel: str) -> Callable[[Simbolo], Simbolo]:
    def f(x: Simbolo) -> Simbolo:
        s, p, _ = partes_sinal(x)
        return sinal(s, p, papel)
    return f


def _com_propagacao(prop: str) -> Callable[[Simbolo], Simbolo]:
    def f(x: Simbolo) -> Simbolo:
        s, _, r = partes_sinal(x)
        return sinal(s, prop, r)
    return f


def _dispara_e_libera(x: Simbolo) -> Simbolo:
    """Candidata sobrevivente: torna-se disparada (se ainda neutra) e perde o papel."""
    s, p, _ = partes_sinal(x)
    return sinal(s, p or "f", "")


def _desmarca_bit(x: Simbolo) -> Simbolo:
    return x[0]


def _marca_bit(x: Simbolo) -> Simbolo:
    return x + "*"


def construir() -> Tuple[Delta, List[Regra]]:
    """Constrói δ e a lista de regras compactas que a descrevem."""
    c = _Construtor()
    R, L = "R", "L"
    entrada_e_branco = SIGMA + (BRANCO,)

    # ---------------- Fase 1: validação (autômato da Etapa 2, Seção 3.5) ----------------
    validacao = [
        ("q0", [(("(",), "v1")]),
        ("v1", [(SINAIS, "v2")]),
        ("v2", [(BITS, "v3")]),
        ("v3", [(BITS, "v3"), (("|",), "v4")]),
        ("v4", [(SINAIS, "v5")]),
        ("v5", [(BITS, "v6")]),
        ("v6", [(BITS, "v6"), ((FECHA,), "v7")]),
        ("v7", [(("(",), "v1")]),
    ]
    for estado, casos in validacao:
        for simbolos, prox in casos:
            c.regra(estado, simbolos, prox, R)
    c.regra("v7", [BRANCO], "v_retorna", L, classe="B (fim da entrada)")
    for estado, _ in validacao:
        c.demais(estado, entrada_e_branco, Q_REJEITA, R, classe="qualquer outro símbolo de Σ ∪ {B}")
    c.regra("v_retorna", SIGMA, "v_retorna", L, classe="Σ")
    c.regra("v_retorna", [BRANCO], "p_busca_teste", R, escrita=MARCADOR_FASE2,
            classe="B (antes da entrada)", escrita_desc="#P")

    # ---------------- Fase 2: laço de partidas ----------------
    c.regra("p_busca_teste", [abre(), barra()], "p_marca_partida", R, classe="delimitador não testado")
    c.regra("p_busca_teste", [BRANCO], "p_inicia_fase3", L, classe="B")
    c.demais("p_busca_teste", LIVRES, "p_busca_teste", R, classe="demais símbolos")
    for s in SINAIS:
        c.regra("p_marca_partida", [s], "c_volta_" + s, L, escrita=sinal(s, "", "s"),
                classe=f"'{s}'", escrita_desc=f"'{s}s' (origem)")
    c.regra("p_inicia_fase3", [MARCADOR_FASE2], "f3_busca_condenada", R, escrita=MARCADOR_FASE3,
            classe="#P", escrita_desc="#Q")
    c.demais("p_inicia_fase3", LIVRES, "p_inicia_fase3", L, classe="demais símbolos")

    # ---------------- Sub-rotina: dispara ocorrências do complemento da origem ----------------
    for s in SINAIS:
        c.regra("c_volta_" + s, MARCADORES, "c_candidatas_" + s, R, classe="marcador")
        c.demais("c_volta_" + s, INTERNOS, "c_volta_" + s, L, classe="demais símbolos")
        c.regra("c_candidatas_" + s, sinais_com(oposto(s), papel=[""]), "c_candidatas_" + s, R,
                escrita=_com_papel("c"), classe=f"sinal '{oposto(s)}' com papel neutro",
                escrita_desc="papel 'c' (candidata)")
        c.regra("c_candidatas_" + s, [BRANCO], "c_busca_origem", L, classe="B")
        c.demais("c_candidatas_" + s, INTERNOS, "c_candidatas_" + s, R, classe="demais símbolos")

    c.regra("c_busca_origem", sinais_com(papel=["s"]), "c_bit_origem", R, classe="sinal com papel 's'")
    c.demais("c_busca_origem", INTERNOS, "c_busca_origem", L, classe="demais símbolos")

    c.regra("c_bit_origem", BITS_MARCADOS, "c_bit_origem", R, classe="bit já comparado")
    for b in BITS:
        c.regra("c_bit_origem", [b], "c_leva_" + b, L, escrita=b + "*", classe=f"'{b}'",
                escrita_desc=f"'{b}*'")
    c.regra("c_bit_origem", DELIM_BARRA + (FECHA,), "c_fim_origem", L, classe="'|' ou ')' (fim do nome)")

    for b in BITS:
        outro = "1" if b == "0" else "0"
        c.regra("c_leva_" + b, MARCADORES, "c_varre_" + b, R, classe="marcador")
        c.demais("c_leva_" + b, INTERNOS, "c_leva_" + b, L, classe="demais símbolos")

        c.regra("c_varre_" + b, sinais_com(papel=["c"]), "c_compara_" + b, R, classe="sinal candidata")
        c.regra("c_varre_" + b, [BRANCO], "c_busca_origem", L, classe="B")
        c.demais("c_varre_" + b, INTERNOS, "c_varre_" + b, R, classe="demais símbolos")

        c.regra("c_compara_" + b, BITS_MARCADOS, "c_compara_" + b, R, classe="bit já comparado")
        c.regra("c_compara_" + b, [b], "c_varre_" + b, R, escrita=b + "*", classe=f"'{b}' (igual)",
                escrita_desc=f"'{b}*'")
        c.regra("c_compara_" + b, [outro], "c_descarta_" + b, L, classe=f"'{outro}' (diferente)")
        c.regra("c_compara_" + b, DELIM_BARRA + (FECHA,), "c_descarta_" + b, L,
                classe="'|' ou ')' (nome da candidata acabou)")

        c.regra("c_descarta_" + b, TODOS_BITS, "c_descarta_" + b, L, classe="bit")
        c.regra("c_descarta_" + b, sinais_com(papel=["c"]), "c_varre_" + b, R, escrita=_com_papel(""),
                classe="sinal candidata", escrita_desc="papel neutro")

    c.regra("c_fim_origem", MARCADORES, "c_varre_final", R, classe="marcador")
    c.demais("c_fim_origem", INTERNOS, "c_fim_origem", L, classe="demais símbolos")

    c.regra("c_varre_final", sinais_com(papel=["c"]), "c_confere_final", R, classe="sinal candidata")
    c.regra("c_varre_final", [BRANCO], "c_aplica", L, classe="B")
    c.demais("c_varre_final", INTERNOS, "c_varre_final", R, classe="demais símbolos")

    c.regra("c_confere_final", BITS_MARCADOS, "c_confere_final", R, classe="bit já comparado")
    c.regra("c_confere_final", BITS, "c_descarta_final", L, classe="bit não comparado (nome mais longo)")
    c.regra("c_confere_final", DELIM_BARRA + (FECHA,), "c_varre_final", R,
            classe="'|' ou ')' (nomes idênticos)")

    c.regra("c_descarta_final", TODOS_BITS, "c_descarta_final", L, classe="bit")
    c.regra("c_descarta_final", sinais_com(papel=["c"]), "c_varre_final", R, escrita=_com_papel(""),
            classe="sinal candidata", escrita_desc="papel neutro")

    c.regra("c_aplica", sinais_com(papel=["c"]), "c_aplica", L, escrita=_dispara_e_libera,
            classe="sinal candidata (sobrevivente)", escrita_desc="disparada ('f' se neutra), papel neutro")
    c.regra("c_aplica", sinais_com(papel=["s"]), "c_aplica", L, escrita=_com_papel(""),
            classe="sinal origem", escrita_desc="papel neutro")
    c.regra("c_aplica", BITS_MARCADOS, "c_aplica", L, escrita=_desmarca_bit, classe="bit marcado",
            escrita_desc="desmarca")
    c.regra("c_aplica", [MARCADOR_FASE2], "p_busca_disparada", R, classe="#P (retorno à fase 2)")
    c.regra("c_aplica", [MARCADOR_FASE3], "f3_confere", R, classe="#Q (retorno à fase 3)")
    c.demais("c_aplica", INTERNOS, "c_aplica", L, classe="demais símbolos")

    # ---------------- Fase 2: propagação até o ponto fixo ----------------
    c.regra("p_busca_disparada", sinais_com(prop=["f"], papel=[""]), "p_qual_literal", L,
            escrita=_com_propagacao("e"), classe="sinal disparado ('f')", escrita_desc="propagação 'e'")
    c.regra("p_busca_disparada", [BRANCO], "p_fim_volta", L, classe="B (ponto fixo)")
    c.demais("p_busca_disparada", LIVRES, "p_busca_disparada", R, classe="demais símbolos")

    c.regra("p_qual_literal", DELIM_ABRE, "p_vai_barra", R, classe="'(' (1º literal)")
    c.regra("p_qual_literal", DELIM_BARRA, "p_parceira_esq", L, classe="'|' (2º literal)")

    c.regra("p_vai_barra", DELIM_BARRA, "p_parceira_dir", R, classe="'|'")
    c.regra("p_vai_barra", sinais_com(papel=[""]) + BITS, "p_vai_barra", R, classe="sinal ou bit")

    for s in SINAIS:
        c.regra("p_parceira_dir", sinais_com(s, papel=[""]), "c_volta_" + s, L, escrita=_com_papel("s"),
                classe=f"sinal '{s}'", escrita_desc="papel 's' (origem)")
        c.regra("p_parceira_esq", sinais_com(s, papel=[""]), "c_volta_" + s, L, escrita=_com_papel("s"),
                classe=f"sinal '{s}'", escrita_desc="papel 's' (origem)")
    c.regra("p_parceira_esq", BITS, "p_parceira_esq", L, classe="bit")

    c.regra("p_fim_volta", [MARCADOR_FASE2], "p_fim_busca", R, classe="#P")
    c.demais("p_fim_volta", LIVRES, "p_fim_volta", L, classe="demais símbolos")

    c.regra("p_fim_busca", [abre(), barra()], "p_fim_le", R, classe="delimitador não testado")
    c.demais("p_fim_busca", LIVRES, "p_fim_busca", R, classe="demais símbolos")

    c.regra("p_fim_le", sinais_com(prop=["f", "e"], papel=[""]), "p_condena", L,
            classe="sinal disparado ('f' ou 'e')")
    c.regra("p_fim_le", sinais_com(prop=[""], papel=[""]), "p_nao_condena", L, classe="sinal neutro")

    c.regra("p_condena", [abre()], "p_limpa_dir", R, escrita=abre("d"), classe="'('", escrita_desc="'(d'")
    c.regra("p_condena", [barra()], "p_limpa_dir", R, escrita=barra("d"), classe="'|'", escrita_desc="'|d'")
    c.regra("p_nao_condena", [abre()], "p_limpa_dir", R, escrita=abre("n"), classe="'('", escrita_desc="'(n'")
    c.regra("p_nao_condena", [barra()], "p_limpa_dir", R, escrita=barra("n"), classe="'|'",
            escrita_desc="'|n'")

    for estado, mov, fim, prox in (("p_limpa_dir", R, BRANCO, "p_limpa_esq"),
                                   ("p_limpa_esq", L, MARCADOR_FASE2, "p_busca_teste")):
        c.regra(estado, sinais_com(prop=["f", "e"], papel=[""]), estado, mov, escrita=_com_propagacao(""),
                classe="sinal disparado ou expandido", escrita_desc="propagação neutra")
        c.regra(estado, [fim], prox, R if fim == MARCADOR_FASE2 else L, classe=fim)
        c.demais(estado, LIVRES, estado, mov, classe="demais símbolos")

    # ---------------- Fase 3: conferência dos pares condenados ----------------
    c.regra("f3_busca_condenada", [abre("d"), barra("d")], "f3_marca_origem", R, classe="delimitador condenado")
    c.regra("f3_busca_condenada", [BRANCO], Q_ACEITA, R, classe="B (nenhuma contradição)")
    c.demais("f3_busca_condenada", LIVRES, "f3_busca_condenada", R, classe="demais símbolos")
    for s in SINAIS:
        c.regra("f3_marca_origem", [s], "c_volta_" + s, L, escrita=sinal(s, "", "s"),
                classe=f"'{s}'", escrita_desc=f"'{s}s' (origem)")

    c.regra("f3_confere", [abre("d"), barra("d")], "f3_confere_d", R, classe="delimitador condenado")
    c.regra("f3_confere", sinais_com(prop=["f"], papel=[""]), "f3_confere", R, escrita=_com_propagacao(""),
            classe="sinal disparado", escrita_desc="propagação neutra")
    c.regra("f3_confere", [BRANCO], "f3_volta", L, classe="B")
    c.demais("f3_confere", LIVRES, "f3_confere", R, classe="demais símbolos")

    c.regra("f3_confere_d", sinais_com(prop=["f"], papel=[""]), Q_REJEITA, R,
            classe="sinal disparado (ℓ e ¬ℓ condenados)")
    c.regra("f3_confere_d", [abre(), abre("n"), barra(), barra("n"), FECHA], "f3_confere", R,
            classe="delimitador não condenado ou ')'")
    c.regra("f3_confere_d", [BRANCO], "f3_volta", L, classe="B")
    c.demais("f3_confere_d", LIVRES, "f3_confere_d", R, classe="demais símbolos")

    c.regra("f3_volta", [MARCADOR_FASE3], "f3_baixa", R, classe="#Q")
    c.demais("f3_volta", LIVRES, "f3_volta", L, classe="demais símbolos")

    c.regra("f3_baixa", [abre("d")], "f3_busca_condenada", R, escrita=abre("n"), classe="'(d'",
            escrita_desc="'(n'")
    c.regra("f3_baixa", [barra("d")], "f3_busca_condenada", R, escrita=barra("n"), classe="'|d'",
            escrita_desc="'|n'")
    c.demais("f3_baixa", LIVRES, "f3_baixa", R, classe="demais símbolos")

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
    """Nome do estado na tabela de descrições (c_volta_+ → c_volta_σ, c_varre_0 → c_varre_β)."""
    if estado in DESCRICAO_ESTADOS:
        return estado
    base, sufixo = estado[:-1], estado[-1]
    return base + ("σ" if sufixo in SINAIS else "β")


_NOMES_PROP = {"": "neutra", "f": "disparada", "e": "disparada e expandida"}
_NOMES_PAPEL = {"": "neutro", "s": "origem", "c": "candidata"}
_NOMES_TESTE = {"": "não testada", "n": "testada, não condenada", "d": "condenada"}


def significado(x: Simbolo) -> str:
    """Significado de um símbolo de Γ."""
    if x == BRANCO:
        return "branco B (fora de Σ)"
    if x == MARCADOR_FASE2:
        return "marcador do início da fita durante a fase 2"
    if x == MARCADOR_FASE3:
        return "marcador do início da fita durante a fase 3"
    if x in TODOS_BITS:
        return f"bit {x[0]} do nome" + (" (já comparado)" if x.endswith("*") else "")
    if x == FECHA:
        return "fim de cláusula"
    if x in DELIMITADORES:
        qual = "início de cláusula (antes do 1º literal)" if x[0] == "(" else "separador (antes do 2º literal)"
        return f"{qual}; ocorrência {_NOMES_TESTE[x[1:]]}"
    s, p, r = partes_sinal(x)
    return f"sinal {'positivo' if s == '+' else 'negativo'}; propagação {_NOMES_PROP[p]}; papel {_NOMES_PAPEL[r]}"


def _md(x: str) -> str:
    """Símbolo como código Markdown, com a barra vertical escapada para tabelas."""
    return "`" + x.replace("|", "\\|") + "`"


def _texto_md(texto: str) -> str:
    """Texto livre dentro de célula de tabela Markdown."""
    return texto.replace("|", "\\|")


def tabela_gamma_markdown() -> str:
    linhas = ["| Símbolo | ∈ Σ? | Significado |", "|---|---|---|"]
    for x in GAMMA:
        linhas.append(f"| {_md(x)} | {'sim' if x in SIGMA else 'não'} | {significado(x)} |")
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
    import re

    for r in REGRAS:
        if len(r.simbolos) <= 6:
            lidos = " ".join(_md(x) for x in r.simbolos)
            redundante = r.classe in (" ".join(r.simbolos), f"'{r.simbolos[0]}'")
            if r.classe and not redundante:
                lidos = f"{_texto_md(r.classe)}: {lidos}"
        else:
            lidos = f"{_texto_md(r.classe)} ({len(r.simbolos)} símbolos)"
        m = re.fullmatch(r"'([^']+)'(.*)", r.escrita_desc)
        if m:  # símbolo fixo, por exemplo "'+s' (origem)"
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


def diagrama_mermaid() -> str:
    """Diagrama de estados (Mermaid) gerado de δ: uma aresta por par (q, p), q ≠ p."""
    def ident(q: str) -> str:
        return q.replace("+", "mais").replace("-", "menos")

    fases: Dict[str, List[Estado]] = {}
    for q in Q:
        fases.setdefault(DESCRICAO_ESTADOS[familia(q)][0], []).append(q)
    linhas = ["flowchart LR"]
    for i, (fase, estados) in enumerate(fases.items()):
        linhas.append(f'  subgraph F{i}["{fase}"]')
        for q in estados:
            linhas.append(f'    {ident(q)}["{q}"]')
        linhas.append("  end")
    arestas = sorted({(q, p) for (q, _), (p, _, _) in DELTA.items() if q != p})
    for q, p in arestas:
        linhas.append(f"  {ident(q)} --> {ident(p)}")
    return "\n".join(linhas)


if __name__ == "__main__":
    print(resumo())
    problemas = verificar_estrutura()
    print("Verificação estrutural:", "OK" if not problemas else problemas)
