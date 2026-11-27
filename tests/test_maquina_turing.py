"""
test_maquina_turing.py — Testes automatizados da Máquina de Turing de L2SAT.

Execução (na raiz do projeto):
    python -m unittest discover -s tests -v
ou, se o pytest estiver instalado:
    python -m pytest tests -v

Organização:
  * CASOS — tabela de casos (entrada, resultado esperado, justificativa), usada nos
    testes de aceitação, rejeição e entradas inválidas e no relatório da Etapa 5;
  * testes da definição formal (7-upla), do simulador (fita, passos, limite),
    da codificação, do gerador e da comparação com os algoritmos de referência.
"""

import csv
import inspect
import os
import random
import sys
import unittest
from collections import namedtuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

import delta_l2sat as definicao  # noqa: E402
from algoritmo_referencia import (comparar_com_mt, decidir_referencia, resolver_2sat,  # noqa: E402
                                  satisfativel_forca_bruta)
from codificacao import (avaliar, codificar, decodificar, eh_bem_formada, formula_de_inteiros,  # noqa: E402
                         formula_para_texto, validar_entrada)
from gerador_instancias import FAMILIAS, gerar_instancia, gerar_lote  # noqa: E402
from maquina_turing import (ACEITA, INTERROMPIDA, REJEITA, SEM_TRANSICAO, MaquinaTuring,  # noqa: E402
                            TuringMachine, executar_palavra, interpretar_resultado)
# %% Tabela de casos de teste

# ---------------------------------------------------------------------------
# Tabela de casos
#   esperado: "ACEITA", "REJEITA" ou "ValueError" (entrada recusada pelo construtor)
#   status:   situação final esperada da MT
# ---------------------------------------------------------------------------
Caso = namedtuple("Caso", "id categoria entrada formula esperado status justificativa")

CASOS = [
    # ---------------- Aceitação ----------------
    Caso("A1", "aceitação", "(+1|+1)", "(x1 ∨ x1)", "ACEITA", ACEITA,
         "Fórmula simples: cláusula unitária x1, satisfeita por x1 = 1."),
    Caso("A2", "aceitação", "(+1|+10)(-1|+11)(-10|-11)", "φ1 da Etapa 2", "ACEITA", ACEITA,
         "Várias cláusulas: x1 = 1, x2 = 0, x3 = 1 satisfaz todas."),
    Caso("A3", "aceitação", "(+1|+10)(+1|-10)(-10|+11)(+11|+1)", "(x1∨x2)(x1∨¬x2)(¬x2∨x3)(x3∨x1)", "ACEITA",
         ACEITA, "Variáveis repetidas (x1 em três cláusulas): x1 = 1 e x2 = 0 satisfazem."),
    Caso("A4", "aceitação", "(+1|-10)(-1|+10)", "(x1 ∨ ¬x2) ∧ (¬x1 ∨ x2)", "ACEITA", ACEITA,
         "Literais positivos e negativos: x1 ↔ x2; basta x1 = x2."),
    Caso("A5", "aceitação", "(-1|-10)(-10|-11)(-11|-1)", "só literais negativos", "ACEITA", ACEITA,
         "Todas as variáveis falsas satisfazem as três cláusulas."),
    Caso("A6", "aceitação", "(+1|-1)", "(x1 ∨ ¬x1)", "ACEITA", ACEITA,
         "Tautologia: verdadeira para qualquer valor de x1."),
    Caso("A7", "aceitação", "(-1|+10)(-10|+11)(-11|+100)(-100|+1)", "anel x1→x2→x3→x4→x1", "ACEITA", ACEITA,
         "Cadeia longa sem contradição: todas verdadeiras (ou todas falsas) satisfazem."),
    Caso("A8", "aceitação", "(+01|+01)(-1|-1)", "x[01] ∧ ¬x[1]", "ACEITA", ACEITA,
         "Nomes '01' e '1' são variáveis distintas (convenção da Etapa 2)."),
    Caso("A9", "aceitação", "(+0|-0)", "(x0 ∨ ¬x0)", "ACEITA", ACEITA,
         "O nome '0' é válido."),
    # ---------------- Rejeição (bem formadas, insatisfatíveis) ----------------
    Caso("R1", "rejeição", "(+1|+1)(-1|-1)", "x1 ∧ ¬x1", "REJEITA", REJEITA,
         "Insatisfatível: exige x1 = 1 e x1 = 0."),
    Caso("R2", "rejeição", "(+1|+10)(+1|-10)(-1|+10)(-1|-10)", "φ4 da Etapa 2", "REJEITA", REJEITA,
         "Contradição envolvendo variáveis: cada atribuição de (x1, x2) falsifica uma cláusula."),
    Caso("R3", "rejeição", "(+1|+10)(-1|+11)(-10|+11)(-11|+100)(-100|-11)", "φ5 da Etapa 2", "REJEITA",
         REJEITA, "Implicações contraditórias: x3 → x4 → ¬x3 e ¬x3 → ¬x1 → x2 → x3."),
    Caso("R4", "rejeição", "(-1|+10)(-10|+11)(-11|-1)(+1|+100)(-100|+1)", "x1⇝¬x1 e ¬x1⇝x1 por cadeias",
         "REJEITA", REJEITA, "x1 → x2 → x3 → ¬x1 e ¬x1 → x4 → x1: x1 e ¬x1 na mesma SCC."),
    Caso("R5", "rejeição", "(+1|+1)(-1|+10)(-10|-1)", "x1 ∧ (x1→x2) ∧ (x2→¬x1)", "REJEITA", REJEITA,
         "Contradição por propagação: x1 força x2, que força ¬x1."),
    Caso("R6", "rejeição", "(+01|+01)(-01|-01)", "x[01] ∧ ¬x[01]", "REJEITA", REJEITA,
         "Mesma contradição de R1 com nome de dois bits."),
    # ---------------- Entradas inválidas ----------------
    Caso("I1", "inválida", "(+2|-1)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: '2' ∉ Σ; a fase 1 não tem transição para ele."),
    Caso("I2", "inválida", "(+1|-10)&(+1|+1)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: '&' ∉ Σ (a conjunção é implícita)."),
    Caso("I3", "inválida", "(+1|-10", "—", "REJEITA", REJEITA,
         "Codificação incompleta: a cláusula não é fechada (v6 lê B)."),
    Caso("I4", "inválida", "(+1|-10)(", "—", "REJEITA", REJEITA,
         "Codificação incompleta: cláusula iniciada e não concluída (v1 lê B)."),
    Caso("I5", "inválida", "+1|-10)", "—", "REJEITA", REJEITA,
         "Malformada: não começa com '(' (q0 lê '+')."),
    Caso("I6", "inválida", "(+1)", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: apenas um (v3 lê ')')."),
    Caso("I7", "inválida", "(+1|-10|+11)", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: três (v6 lê '|')."),
    Caso("I8", "inválida", "()", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: cláusula vazia (v1 lê ')')."),
    Caso("I9", "inválida", "(1|-10)", "—", "REJEITA", REJEITA,
         "Malformada: literal sem sinal (v1 lê '1')."),
    Caso("I10", "inválida", "(+|-1)", "—", "REJEITA", REJEITA,
         "Malformada: nome de variável vazio (v2 lê '|')."),
    Caso("I11", "inválida", "(--1|+1)", "—", "REJEITA", REJEITA,
         "Malformada: sinal duplicado (v2 lê '-')."),
    Caso("I12", "inválida", "(+1|-10))", "—", "REJEITA", REJEITA,
         "Malformada: ')' excedente (v7 lê ')')."),
    Caso("I13", "inválida", "", "ε", "REJEITA", REJEITA,
         "Entrada vazia: pela convenção adotada, ε ∉ L2SAT (m ≥ 1); q0 lê B."),
    Caso("I14", "inválida", "(+1|-1 0)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: o espaço ∉ Σ."),
    Caso("I15", "inválida", "(+1|+1)_(-1|-1)", "—", "ValueError", None,
         "O branco B não pode fazer parte da entrada: o construtor recusa a palavra."),
]


def executar_caso(caso: Caso):
    """Executa um caso e devolve (obtido, status, passos, interpretação)."""
    try:
        r = executar_palavra(caso.entrada, step_limit=10**7)
    except ValueError as e:
        return "ValueError", None, 0, str(e)
    obtido = "ACEITA" if r.aceita else ("INTERROMPIDA" if r.status == INTERROMPIDA else "REJEITA")
    return obtido, r.status, r.passos, interpretar_resultado(r)


def tabela_casos():
    """Linhas do relatório: id, categoria, entrada, fórmula, esperado, obtido, status, passos, ok, justificativa."""
    linhas = []
    for c in CASOS:
        obtido, status, passos, interp = executar_caso(c)
        ok = obtido == c.esperado and status == c.status
        linhas.append((c.id, c.categoria, c.entrada, c.formula, c.esperado, obtido, status, passos, ok,
                       c.justificativa, interp))
    return linhas
# %% Testes dos casos de aceitação, rejeição e entradas inválidas


# ---------------------------------------------------------------------------
# 1. Casos de aceitação, rejeição e entradas inválidas
# ---------------------------------------------------------------------------
class TestCasos(unittest.TestCase):
    def _verificar(self, categoria):
        for c in (x for x in CASOS if x.categoria == categoria):
            with self.subTest(caso=c.id, entrada=c.entrada):
                obtido, status, _, interp = executar_caso(c)
                self.assertEqual(obtido, c.esperado, interp)
                self.assertEqual(status, c.status)

    def test_aceitacao(self):
        self._verificar("aceitação")

    def test_rejeicao(self):
        self._verificar("rejeição")

    def test_entradas_invalidas(self):
        self._verificar("inválida")

    def test_tabela_coerente_com_referencias(self):
        """O resultado esperado de cada caso concorda com a referência independente."""
        for c in CASOS:
            with self.subTest(caso=c.id):
                if c.esperado == "ValueError":
                    self.assertIn("_", c.entrada)
                    continue
                ref = decidir_referencia(c.entrada)
                if c.categoria == "inválida":
                    self.assertIsNone(ref, "caso inválido deveria ser malformado")
                else:
                    self.assertEqual(ref, c.esperado == "ACEITA")
                    self.assertEqual(satisfativel_forca_bruta(decodificar(c.entrada)), c.esperado == "ACEITA")

    def test_interpretacao_distingue_malformada_de_insatisfativel(self):
        self.assertIn("malformada", executar_palavra("(+1)").motivo)
        self.assertIn("insatisfatível", executar_palavra("(+1|+1)(-1|-1)").motivo)
        self.assertIn("fora de Σ", executar_palavra("(+2|+1)").motivo)
        self.assertIn("satisfatível", executar_palavra("(+1|+1)").motivo)
# %% Testes da definição formal


# ---------------------------------------------------------------------------
# 2. Definição formal (7-upla)
# ---------------------------------------------------------------------------
class TestDefinicaoFormal(unittest.TestCase):
    def test_verificacao_estrutural(self):
        self.assertEqual(definicao.verificar_estrutura(), [])

    def test_componentes(self):
        self.assertEqual(len(definicao.Q), 51)
        self.assertEqual(set(definicao.SIGMA), set("()|+-01"))
        self.assertTrue(set(definicao.SIGMA) < set(definicao.GAMMA))
        self.assertNotIn(definicao.BRANCO, definicao.SIGMA)
        self.assertEqual(definicao.F, frozenset({"q_aceita"}))
        self.assertEqual(definicao.Q0, "q0")

    def test_estados_de_parada_sem_transicoes(self):
        for (q, _) in definicao.DELTA:
            self.assertNotIn(q, ("q_aceita", "q_rejeita"))

    def test_fase1_total_sobre_sigma_e_branco(self):
        for q in ("q0", "v1", "v2", "v3", "v4", "v5", "v6", "v7"):
            for x in definicao.SIGMA + (definicao.BRANCO,):
                self.assertIn((q, x), definicao.DELTA)

    def test_simulador_usa_a_delta_da_definicao(self):
        self.assertIs(TuringMachine.delta, definicao.DELTA)
        self.assertIs(MaquinaTuring, TuringMachine)

    @unittest.skipUnless(os.path.exists(os.path.join(RAIZ, "docs", "delta_l2sat_completa.csv")),
                         "documentação do repositório indisponível (por exemplo, no Colab)")
    def test_csv_da_documentacao_atualizado(self):
        """docs/delta_l2sat_completa.csv deve ser idêntico à δ executada."""
        caminho = os.path.join(RAIZ, "docs", "delta_l2sat_completa.csv")
        with open(caminho, encoding="utf-8") as f:
            linhas = [tuple(l) for l in list(csv.reader(f))[1:]]
        self.assertEqual(linhas, [tuple(l) for l in definicao.linhas_delta()])

    @unittest.skipUnless(os.path.exists(os.path.join(RAIZ, "docs", "etapa3_definicao_formal.md")),
                         "documentação do repositório indisponível (por exemplo, no Colab)")
    def test_documentacao_com_resumo_atual(self):
        caminho = os.path.join(RAIZ, "docs", "etapa3_definicao_formal.md")
        with open(caminho, encoding="utf-8") as f:
            self.assertIn(definicao.resumo(), f.read())
# %% Testes do simulador


# ---------------------------------------------------------------------------
# 3. Simulador: fita, passos, limite, histórico
# ---------------------------------------------------------------------------
class MaquinaEsquerda(TuringMachine):
    """Máquina de brinquedo que anda para a esquerda além do início da fita."""
    delta = {("a", "_"): ("b", "x", "L"), ("b", "_"): ("c", "y", "L"), ("c", "_"): ("fim", "z", "R")}
    estado_inicial = "a"
    estados_aceitacao = frozenset({"fim"})
    estado_rejeicao = "rej"
    branco = "_"


class MaquinaLaco(TuringMachine):
    """Máquina de brinquedo que nunca para: anda para a direita para sempre."""
    delta = {("q", "_"): ("q", "_", "R"), ("q", "1"): ("q", "1", "R")}
    estado_inicial = "q"
    estados_aceitacao = frozenset({"fim"})
    estado_rejeicao = "rej"
    branco = "_"


class TestSimulador(unittest.TestCase):
    def test_assinatura_do_template(self):
        params = inspect.signature(TuringMachine.execute).parameters
        self.assertEqual(params["step_limit"].default, 300000)
        aceita, passos, fita = TuringMachine("(+1|+1)").execute()
        self.assertIsInstance(aceita, bool)
        self.assertIsInstance(passos, int)
        self.assertIsInstance(fita, list)

    def test_step_conta_um_passo_por_transicao(self):
        mt = TuringMachine("(+1|-1)")
        anterior = mt.steps
        while mt.step():
            self.assertEqual(mt.steps, anterior + 1)
            anterior = mt.steps
        self.assertEqual(mt.steps, anterior + 1)      # o último passo leva ao estado de parada
        self.assertEqual(mt.status, ACEITA)
        self.assertFalse(mt.step())                  # parada é definitiva
        self.assertEqual(mt.steps, anterior + 1)

    def test_step_e_execute_equivalentes(self):
        rng = random.Random(2026)
        for t in range(150):
            if rng.random() < 0.8:
                w = gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 6), rng.randint(2, 7), t).palavra
            else:
                w = "".join(rng.choice("()|+-01") for _ in range(rng.randint(0, 12)))
            with self.subTest(entrada=w):
                a = TuringMachine(w)
                ra = a.execute(10**7)
                b = TuringMachine(w)
                while b.step():
                    pass
                self.assertEqual(ra, (b.status == ACEITA, b.steps, b.final_tape()))
                self.assertEqual((a.state, a.head, a.status), (b.state, b.head, b.status))

    def test_fase1_custa_2n_mais_2_passos(self):
        """Na entrada bem formada, a validação leva exatamente 2|w| + 2 passos até p_busca_teste."""
        for w in ["(+1|+1)", "(+1|-10)(+10|+1)", gerar_instancia("aleatoria", 8, 6, 1).palavra]:
            mt = TuringMachine(w)
            while mt.state != "p_busca_teste":
                mt.step()
            self.assertEqual(mt.steps, 2 * len(w) + 2)
            self.assertEqual(mt.head, 0)
            self.assertEqual(mt.final_tape()[0], definicao.MARCADOR_FASE2)

    def test_fita_expande_para_a_esquerda(self):
        mt = MaquinaEsquerda("")
        aceita, passos, fita = mt.execute()
        self.assertTrue(aceita)
        self.assertEqual(passos, 3)
        self.assertEqual(fita, ["z", "y", "x"])
        self.assertEqual(mt.head, -1)

    def test_fita_expande_para_a_direita_e_limite_detecta_laco(self):
        mt = MaquinaLaco("1")
        aceita, passos, _ = mt.execute(step_limit=1000)
        self.assertFalse(aceita)
        self.assertEqual(passos, 1000)
        self.assertEqual(mt.status, INTERROMPIDA)
        self.assertEqual(mt.head, 1000)

    def test_limite_interrompe_e_execucao_pode_continuar(self):
        direto = TuringMachine("(+1|+1)(-1|-1)")
        _, passos_direto, fita_direta = direto.execute()
        mt = TuringMachine("(+1|+1)(-1|-1)")
        aceita, passos, _ = mt.execute(step_limit=100)
        self.assertEqual((aceita, passos, mt.status), (False, 100, INTERROMPIDA))
        aceita, passos, fita = mt.execute()
        self.assertEqual((aceita, passos, fita, mt.status), (False, passos_direto, fita_direta, REJEITA))

    def test_execucao_deterministica(self):
        w = gerar_instancia("aleatoria", 6, 8, 3).palavra
        resultados = {TuringMachine(w).execute() [1] for _ in range(10)}
        self.assertEqual(len(resultados), 1)

    def test_historico(self):
        mt = TuringMachine("(+1|+1)", registrar_historico=True, limite_historico=5)
        aceita, passos, _ = mt.execute()
        self.assertTrue(aceita)
        self.assertEqual(len(mt.historico), 5)
        self.assertTrue(mt.historico_truncado)
        self.assertEqual(mt.historico[0], (1, "q0", 0, "(", "(", "R", "v1"))
        self.assertEqual(passos, TuringMachine("(+1|+1)").execute()[1])

    def test_fita_final_sem_brancos_nas_pontas(self):
        _, _, fita = TuringMachine("(+1|+1)").execute()
        self.assertNotEqual(fita[0], definicao.BRANCO)
        self.assertNotEqual(fita[-1], definicao.BRANCO)

    def test_branco_na_entrada_e_recusado(self):
        with self.assertRaises(ValueError):
            TuringMachine("(+1|+1)_")
# %% Testes da codificação e do gerador


# ---------------------------------------------------------------------------
# 4. Codificação e gerador de instâncias
# ---------------------------------------------------------------------------
class TestCodificacao(unittest.TestCase):
    def test_codificar_e_decodificar(self):
        phi = formula_de_inteiros([[1, -2], [2, 3]])
        w = codificar(phi)
        self.assertEqual(w, "(+1|-10)(+10|+11)")
        self.assertEqual(decodificar(w), phi)
        self.assertEqual(formula_para_texto(phi), "(x1 ∨ ¬x2) ∧ (x2 ∨ x3)")

    def test_erros_de_construcao(self):
        with self.assertRaises(ValueError):
            codificar([])
        with self.assertRaises(ValueError):
            formula_de_inteiros([[1, 2, 3]])
        with self.assertRaises(ValueError):
            formula_de_inteiros([[0, 1]])
        with self.assertRaises(ValueError):
            decodificar("(+1)")

    def test_validador_concorda_com_expressao_regular(self):
        rng = random.Random(9)
        for _ in range(3000):
            w = "".join(rng.choice("()|+-01") for _ in range(rng.randint(0, 16)))
            self.assertEqual(validar_entrada(w)[0], eh_bem_formada(w), w)


class TestGerador(unittest.TestCase):
    def test_reprodutivel_e_tamanho_exato(self):
        for fam in FAMILIAS:
            a = gerar_lote(fam, 7, 9, 5, semente_base=100)
            b = gerar_lote(fam, 7, 9, 5, semente_base=100)
            self.assertEqual([x.palavra for x in a], [x.palavra for x in b])
            self.assertEqual({x.tamanho for x in a}, {9 * (2 * 3 + 5)})

    def test_rotulos_de_construcao(self):
        for fam in FAMILIAS:
            for s in range(40):
                inst = gerar_instancia(fam, 1 + s % 7, 2 + s % 9, s)
                if inst.satisfativel_por_construcao is not None:
                    with self.subTest(familia=fam, semente=s):
                        self.assertEqual(satisfativel_forca_bruta(decodificar(inst.palavra)),
                                         inst.satisfativel_por_construcao)

    def test_parametros_invalidos(self):
        with self.assertRaises(ValueError):
            gerar_instancia("insatisfativel", 3, 1, 0)
        with self.assertRaises(ValueError):
            gerar_instancia("inexistente", 3, 3, 0)
# %% Testes contra os algoritmos de referência


# ---------------------------------------------------------------------------
# 5. Comparação com os algoritmos de referência
# ---------------------------------------------------------------------------
class TestReferencia(unittest.TestCase):
    def test_scc_concorda_com_forca_bruta_e_atribuicao_valida(self):
        rng = random.Random(4)
        for _ in range(2000):
            n, m = rng.randint(1, 7), rng.randint(1, 12)
            phi = list(gerar_instancia("aleatoria", n, m, rng.randrange(10**9)).formula)
            sat, alfa = resolver_2sat(phi)
            self.assertEqual(sat, satisfativel_forca_bruta(phi))
            if sat:
                self.assertTrue(avaliar(phi, alfa))

    def test_mt_concorda_com_referencias_em_instancias_pequenas(self):
        rng = random.Random(11)
        palavras = [gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 8), rng.randint(2, 12), s).palavra
                    for s in range(300)]
        resumo = comparar_com_mt(palavras)
        self.assertEqual(resumo["concordam"], resumo["total"], [x for x in resumo["linhas"] if not x["concorda"]])

    def test_mt_concorda_com_scc_em_instancias_maiores(self):
        rng = random.Random(12)
        palavras = [gerar_instancia(rng.choice(FAMILIAS), rng.randint(8, 16), rng.randint(8, 20), s).palavra
                    for s in range(40)]
        resumo = comparar_com_mt(palavras, forca_bruta_ate=0)
        self.assertEqual(resumo["concordam"], resumo["total"])

    def test_mt_rejeita_palavras_aleatorias_malformadas(self):
        rng = random.Random(13)
        for _ in range(1500):
            w = "".join(rng.choice("()|+-01") for _ in range(rng.randint(0, 14)))
            self.assertEqual(executar_palavra(w).aceita, decidir_referencia(w) is True, w)


if __name__ == "__main__":
    unittest.main(verbosity=2)
