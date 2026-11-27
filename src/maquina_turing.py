"""
maquina_turing.py — Simulador da Máquina de Turing (template do professor).

A classe `TuringMachine` segue o template fornecido:

    class TuringMachine:
        delta: Dict[Tuple[str, str], Tuple[str, str, str]]
        def __init__(self, tape): ...
        def step(self): ...             -> keep_running
        def execute(self, step_limit=300000): -> (accept, steps, final_tape)

Observação: o template original anota `Dict[(str, str), (str, str, str)]`, o que
lança TypeError nas versões de Python usadas pelo Colab; a forma correta,
adotada aqui, é `Dict[Tuple[str, str], Tuple[str, str, str]]`.

Por padrão, a máquina carrega a 7-upla de L2SAT definida em `delta_l2sat.py`
(Etapa 3). O simulador em si é genérico: basta trocar os atributos de classe
(`delta`, `estado_inicial`, `estados_aceitacao`, `estado_rejeicao`, `branco`)
numa subclasse para simular outra máquina.

Convenções (Hopcroft, Motwani & Ullman):
  * δ(q, X) = (p, Y, D): no estado q lendo X, escreve Y, move para D ∈ {L, R}
    e vai para o estado p. Cada transição aplicada conta como 1 passo.
  * A máquina para quando não há transição definida. Aceita se, e somente se,
    o estado em que parou pertence a F.
  * A fita é infinita nos dois sentidos; só a parte visitada é guardada.
"""

import argparse
import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import delta_l2sat as definicao

# Situações possíveis de uma execução
EXECUTANDO = "EXECUTANDO"
ACEITA = "ACEITA"                  # parou num estado de F
REJEITA = "REJEITA"                # parou no estado de rejeição
SEM_TRANSICAO = "SEM_TRANSICAO"    # parou por δ indefinida fora de F (também é rejeição)
INTERROMPIDA = "INTERROMPIDA"      # atingiu o limite de passos sem parar (resultado indeterminado)

# Registro do histórico: (passo, estado, posição, lido, escrito, movimento, próximo estado)
Registro = Tuple[int, str, int, str, str, str, str]

_DESLOCAMENTO = {"R": 1, "L": -1}
_TABELAS_COMPILADAS: Dict[int, Tuple[object, dict]] = {}
# %% Classe TuringMachine: a 7-upla e a inicialização


class TuringMachine:
    """Máquina de Turing determinística de fita única, infinita nos dois sentidos."""

    # ---- A 7-upla (atributos de classe; por padrão, a máquina de L2SAT) ----
    delta: Dict[Tuple[str, str], Tuple[str, str, str]] = definicao.DELTA
    estado_inicial: str = definicao.Q0
    estados_aceitacao: frozenset = definicao.F
    estado_rejeicao: str = definicao.Q_REJEITA
    branco: str = definicao.BRANCO

    # Quantas células em branco são acrescentadas quando a cabeça sai da parte guardada.
    BLOCO_EXPANSAO = 64

    def __init__(self, tape: Iterable[str], registrar_historico: bool = False,
                 limite_historico: int = 100_000):
        """
        Inicializa a máquina com a palavra de entrada na fita.

        tape: a palavra de entrada, como string (cada caractere é um símbolo) ou
              como sequência de símbolos. A cabeça começa sobre o 1º símbolo.
        registrar_historico: se True, guarda cada passo em `self.historico`
              (útil para estudar execuções pequenas; deixa a execução mais lenta).
        limite_historico: número máximo de passos guardados no histórico.
        """
        simbolos = list(tape)
        if self.branco in simbolos:
            raise ValueError(f"O símbolo branco {self.branco!r} não pode aparecer na palavra de entrada.")

        # A fita é uma lista que cresce sob demanda. `_origem` é o índice da lista que
        # corresponde à posição 0 da fita (primeiro símbolo da entrada); quando a fita
        # cresce para a esquerda, `_origem` aumenta.
        self._fita: List[str] = simbolos if simbolos else [self.branco]
        self._origem: int = 0
        self._cabeca: int = 0          # índice da lista sob a cabeça

        self.state: str = self.estado_inicial
        self.steps: int = 0
        self.status: str = EXECUTANDO
        self.entrada: Tuple[str, ...] = tuple(simbolos)

        self.registrar_historico = registrar_historico
        self.limite_historico = limite_historico
        self.historico: List[Registro] = []
        self.historico_truncado = False

        self._atualizar_status()
# %% Fita infinita e cabeça de leitura/escrita

    # ------------------------------------------------------------------ fita
    @property
    def head(self) -> int:
        """Posição da cabeça na fita (0 = primeiro símbolo da entrada; negativas à esquerda)."""
        return self._cabeca - self._origem

    def _ler(self) -> str:
        return self._fita[self._cabeca]

    def _mover(self, movimento: str) -> None:
        """Move a cabeça uma célula, expandindo a fita com brancos quando necessário."""
        if movimento == "R":
            self._cabeca += 1
            if self._cabeca == len(self._fita):
                self._fita.extend([self.branco] * self.BLOCO_EXPANSAO)
        elif movimento == "L":
            if self._cabeca == 0:
                self._fita[0:0] = [self.branco] * self.BLOCO_EXPANSAO
                self._cabeca += self.BLOCO_EXPANSAO
                self._origem += self.BLOCO_EXPANSAO
            self._cabeca -= 1
        else:
            raise ValueError(f"Movimento inválido: {movimento!r} (esperado 'L' ou 'R')")

    def final_tape(self) -> List[str]:
        """Conteúdo da fita sem os brancos das extremidades (lista de símbolos)."""
        i, j = 0, len(self._fita)
        while i < j and self._fita[i] == self.branco:
            i += 1
        while j > i and self._fita[j - 1] == self.branco:
            j -= 1
        return self._fita[i:j]

    def configuracao(self, contexto: Optional[int] = None) -> str:
        """Configuração atual: estado, passo e fita com a célula sob a cabeça entre colchetes.
        Sem `contexto`, mostra a parte usada da fita (sem os brancos de sobra das pontas)."""
        if contexto is None:
            usados = [k for k, x in enumerate(self._fita) if x != self.branco] or [self._cabeca]
            ini, fim = min(usados[0], self._cabeca), max(usados[-1], self._cabeca) + 1
        else:
            ini, fim = max(0, self._cabeca - contexto), min(len(self._fita), self._cabeca + contexto + 1)
        celulas = [f"[{x}]" if k == self._cabeca else x for k, x in enumerate(self._fita[ini:fim], ini)]
        texto = " ".join(celulas)
        return f"passo {self.steps} | estado {self.state} | {texto}"
# %% Execução passo a passo: step() e execute()

    # ----------------------------------------------------------- execução
    def _atualizar_status(self) -> None:
        """Classifica a configuração atual: em F, rejeição, sem transição ou executando."""
        if self.state in self.estados_aceitacao:
            self.status = ACEITA
        elif self.state == self.estado_rejeicao:
            self.status = REJEITA
        elif (self.state, self._ler()) not in self.delta:
            self.status = SEM_TRANSICAO
        else:
            self.status = EXECUTANDO

    def step(self) -> bool:
        """
        Executa um passo da MT, caso possível.

        Retorna keep_running: True se a máquina continua em execução depois deste passo,
        False se ela parou (aceitação, rejeição ou ausência de transição).
        """
        if self.status not in (EXECUTANDO, INTERROMPIDA):
            return False
        simbolo = self._ler()
        transicao = self.delta.get((self.state, simbolo))
        if transicao is None:                      # δ indefinida: a máquina para
            self._atualizar_status()
            return False
        proximo, escrito, movimento = transicao
        if self.registrar_historico:
            if len(self.historico) < self.limite_historico:
                self.historico.append((self.steps + 1, self.state, self.head, simbolo, escrito, movimento, proximo))
            else:
                self.historico_truncado = True
        self._fita[self._cabeca] = escrito         # escreve
        self._mover(movimento)                     # move a cabeça
        self.state = proximo                       # muda de estado
        self.steps += 1                            # cada transição conta como 1 passo
        self._atualizar_status()
        return self.status == EXECUTANDO

    def execute(self, step_limit: int = 300000) -> Tuple[bool, int, List[str]]:
        """
        Executa a MT para a fita fornecida até parar ou até o limite máximo de passos.

        Retorna (accept, steps, final_tape):
          accept     — True somente se a máquina parou num estado de aceitação;
          steps      — número total de transições executadas;
          final_tape — conteúdo final da fita (sem brancos nas extremidades).

        Se o limite for atingido antes da parada, `self.status` passa a ser INTERROMPIDA
        e `accept` é False; o resultado deve ser tratado como indeterminado.
        """
        if self.status == INTERROMPIDA:            # permite continuar com um limite maior
            self.status = EXECUTANDO
        if self.registrar_historico:
            while self.steps < step_limit and self.step():
                pass
        else:
            self._executar_rapido(step_limit)
        if self.status == EXECUTANDO:              # ainda havia transição: o limite interrompeu
            self.status = INTERROMPIDA
        return self.status == ACEITA, self.steps, self.final_tape()
# %% Execução rápida: a mesma δ com menos operações por passo

    # A versão rápida aplica exatamente a mesma δ que step(), mas sem chamadas de método por passo:
    # δ é pré-organizada como {estado: {símbolo: (linha do próximo estado, próximo, escrito, ±1)}},
    # o que permite uma única consulta a dicionário por passo. Estados de parada têm linha vazia,
    # então a consulta falha e o laço termina. A equivalência com step() é verificada nos testes.
    @classmethod
    def _tabela_compilada(cls) -> dict:
        chave = id(cls.delta)
        guardado = _TABELAS_COMPILADAS.get(chave)
        if guardado is not None and guardado[0] is cls.delta:
            return guardado[1]
        estados = {q for q, _ in cls.delta} | {p for p, _, _ in cls.delta.values()} | {cls.estado_inicial}
        tabela = {q: {} for q in estados}
        for (q, x), (p, y, d) in cls.delta.items():
            tabela[q][x] = (tabela[p], p, y, _DESLOCAMENTO[d])
        _TABELAS_COMPILADAS[chave] = (cls.delta, tabela)
        return tabela

    def _executar_rapido(self, limite: int) -> None:
        if self.status != EXECUTANDO:
            return
        tabela = self._tabela_compilada()
        fita, cab, origem = self._fita, self._cabeca, self._origem
        estado, passos = self.state, self.steps
        linha = tabela[estado]
        branco, bloco = self.branco, self.BLOCO_EXPANSAO
        tamanho = len(fita)
        while passos < limite:
            t = linha.get(fita[cab])
            if t is None:                          # sem transição (inclui estados de parada)
                break
            linha, estado, fita[cab], d = t        # escreve e muda de estado
            passos += 1
            cab += d                               # move a cabeça
            if cab < 0:                            # expande a fita à esquerda
                fita[0:0] = [branco] * bloco
                cab += bloco
                origem += bloco
                tamanho += bloco
            elif cab == tamanho:                   # expande a fita à direita
                fita.extend([branco] * bloco)
                tamanho += bloco
        self._cabeca, self._origem, self.state, self.steps = cab, origem, estado, passos
        self._atualizar_status()
# %% Funções auxiliares: executar, interpretar e exibir


# Nome usado na seção 3 do enunciado do notebook
MaquinaTuring = TuringMachine


# ---------------------------------------------------------------------------
# Funções auxiliares: executar, interpretar e exibir
# ---------------------------------------------------------------------------
@dataclass
class ResultadoExecucao:
    """Resumo de uma execução da MT sobre uma palavra."""
    palavra: str
    tamanho: int          # |w|, em símbolos
    aceita: bool
    status: str
    passos: int
    tempo_s: float        # tempo de parede do execute(), em segundos
    fita_final: List[str]

    @property
    def motivo(self) -> str:
        return interpretar_resultado(self)


def executar_palavra(palavra: str, step_limit: int = 300000) -> ResultadoExecucao:
    """Cria a MT para `palavra`, executa-a e mede o tempo de execução."""
    mt = TuringMachine(palavra)
    inicio = time.perf_counter()
    aceita, passos, fita = mt.execute(step_limit)
    tempo = time.perf_counter() - inicio
    return ResultadoExecucao(palavra, len(palavra), aceita, mt.status, passos, tempo, fita)


def interpretar_resultado(r: ResultadoExecucao) -> str:
    """
    Explica o resultado em termos da linguagem. A distinção entre "malformada" e
    "insatisfatível" é lida na própria fita final: a fase 1 rejeita antes de escrever
    o marcador, e a fase 3 rejeita com o marcador '#Q' na fita.
    """
    marcador = next((x for x in r.fita_final if x in definicao.MARCADORES), None)
    if r.status == ACEITA:
        return "ACEITA: a fórmula codificada é satisfatível (w ∈ L2SAT)."
    if r.status == REJEITA and marcador is None:
        return "REJEITA: entrada malformada, rejeitada na fase de validação (w ∉ L2SAT)."
    if r.status == REJEITA:
        return "REJEITA: a fórmula é insatisfatível; há ℓ com ℓ ⇝ ¬ℓ e ¬ℓ ⇝ ℓ (w ∉ L2SAT)."
    if r.status == SEM_TRANSICAO and marcador is None:
        return "REJEITA: símbolo fora de Σ na entrada; parada sem transição definida (w ∉ L2SAT)."
    if r.status == SEM_TRANSICAO:
        return "ANOMALIA: parada sem transição fora da fase de validação (indica erro de projeto)."
    if r.status == INTERROMPIDA:
        return "INTERROMPIDA: limite de passos atingido antes da parada; resultado indeterminado."
    return f"Situação inesperada: {r.status}"


def exibir_fita(simbolos: List[str], largura_max: Optional[int] = 200) -> str:
    """Fita como texto, com as células separadas por espaço (símbolos de Γ podem ter 2 caracteres)."""
    texto = " ".join(simbolos)
    if largura_max is not None and len(texto) > largura_max:
        texto = texto[:largura_max] + " …"
    return texto


def resumo_execucao(r: ResultadoExecucao) -> str:
    """Relatório de várias linhas sobre uma execução."""
    return "\n".join([
        f"entrada      : {r.palavra if r.palavra else 'ε (palavra vazia)'}",
        f"tamanho |w|  : {r.tamanho} símbolos",
        f"situação     : {r.status}",
        f"passos       : {r.passos:,}".replace(",", "."),
        f"tempo        : {r.tempo_s:.4f} s",
        f"fita final   : {exibir_fita(r.fita_final)}",
        f"interpretação: {r.motivo}",
    ])


def _principal() -> None:
    p = argparse.ArgumentParser(description="Executa a Máquina de Turing de L2SAT sobre uma palavra.")
    p.add_argument("palavra", help="palavra de entrada, por exemplo '(+1|-10)(+10|+1)'; use '' para ε")
    p.add_argument("--limite", type=int, default=300000, help="limite de passos (padrão: 300000)")
    p.add_argument("--historico", type=int, default=0, metavar="K",
                   help="mostra os K primeiros passos do histórico")
    a = p.parse_args()
    print(resumo_execucao(executar_palavra(a.palavra, a.limite)))
    if a.historico:
        mt = TuringMachine(a.palavra, registrar_historico=True, limite_historico=a.historico)
        mt.execute(a.limite)
        print(f"\nprimeiros {len(mt.historico)} passos (passo, estado, posição, lido, escrito, mov., próximo):")
        for reg in mt.historico:
            print("  ", reg)


if __name__ == "__main__":
    _principal()
