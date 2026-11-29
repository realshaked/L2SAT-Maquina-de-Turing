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
    Caso("A1", "aceitação", "(a|a)", "(a ∨ a)", "ACEITA", ACEITA,
         "Fórmula simples: cláusula unitária a, satisfeita por a = 1."),
    Caso("A2", "aceitação", "(a|b)(-a|c)(-b|-c)", "φ1 da Etapa 2", "ACEITA", ACEITA,
         "Várias cláusulas: a = 1, b = 0, c = 1 satisfaz todas."),
    Caso("A3", "aceitação", "(a|b)(a|-b)(-b|c)(c|a)", "(a∨b)(a∨¬b)(¬b∨c)(c∨a)", "ACEITA",
         ACEITA, "Variáveis repetidas (a em três cláusulas): a = 1 e b = 0 satisfazem."),
    Caso("A4", "aceitação", "(a|-b)(-a|b)", "(a ∨ ¬b) ∧ (¬a ∨ b)", "ACEITA", ACEITA,
         "Literais positivos e negativos: a ↔ b; basta a = b."),
    Caso("A5", "aceitação", "(-a|-b)(-b|-c)(-c|-a)", "só literais negativos", "ACEITA", ACEITA,
         "Todas as variáveis falsas satisfazem as três cláusulas."),
    Caso("A6", "aceitação", "(a|-a)", "(a ∨ ¬a)", "ACEITA", ACEITA,
         "Tautologia: verdadeira para qualquer valor de a."),
    Caso("A7", "aceitação", "(-a|b)(-b|c)(-c|d)(-d|a)", "anel a→b→c→d→a", "ACEITA", ACEITA,
         "Cadeia longa sem contradição: todas verdadeiras (ou todas falsas) satisfazem."),
    Caso("A8", "aceitação", "(a|a)(-b|-b)", "a ∧ ¬b", "ACEITA", ACEITA,
         "Variáveis diferentes com cláusulas unitárias: a = 1 e b = 0."),
    Caso("A9", "aceitação", "(z|-z)", "(z ∨ ¬z)", "ACEITA", ACEITA,
         "A última letra do alfabeto, z, também é variável válida."),
    # ---------------- Rejeição (bem formadas, insatisfatíveis) ----------------
    Caso("R1", "rejeição", "(a|a)(-a|-a)", "a ∧ ¬a", "REJEITA", REJEITA,
         "Insatisfatível: exige a = 1 e a = 0."),
    Caso("R2", "rejeição", "(a|b)(a|-b)(-a|b)(-a|-b)", "φ4 da Etapa 2", "REJEITA", REJEITA,
         "Contradição envolvendo variáveis: cada atribuição de (a, b) falsifica uma cláusula."),
    Caso("R3", "rejeição", "(a|b)(-a|c)(-b|c)(-c|d)(-d|-c)", "φ5 da Etapa 2", "REJEITA",
         REJEITA, "Implicações contraditórias: c → d → ¬c e ¬c → ¬a → b → c."),
    Caso("R4", "rejeição", "(-a|b)(-b|c)(-c|-a)(a|d)(-d|a)", "a⇝¬a e ¬a⇝a por cadeias",
         "REJEITA", REJEITA, "a → b → c → ¬a e ¬a → d → a: a e ¬a na mesma SCC."),
    Caso("R5", "rejeição", "(a|a)(-a|b)(-b|-a)", "a ∧ (a→b) ∧ (b→¬a)", "REJEITA", REJEITA,
         "Contradição por propagação: a força b, que força ¬a."),
    Caso("R6", "rejeição", "(z|z)(-z|-z)", "z ∧ ¬z", "REJEITA", REJEITA,
         "Mesma contradição de R1 com a letra z."),
    # ---------------- Entradas inválidas ----------------
    Caso("I1", "inválida", "(2|-a)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: '2' ∉ Σ; a fase 1 não tem transição para ele."),
    Caso("I2", "inválida", "(a|-b)&(a|a)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: '&' ∉ Σ (a conjunção é implícita)."),
    Caso("I3", "inválida", "(a|-b", "—", "REJEITA", REJEITA,
         "Codificação incompleta: a cláusula não é fechada (v6 lê B)."),
    Caso("I4", "inválida", "(a|-b)(", "—", "REJEITA", REJEITA,
         "Codificação incompleta: cláusula iniciada e não concluída (v1 lê B)."),
    Caso("I5", "inválida", "a|-b)", "—", "REJEITA", REJEITA,
         "Malformada: não começa com '(' (q0 lê 'a')."),
    Caso("I6", "inválida", "(a)", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: apenas um (v3 lê ')')."),
    Caso("I7", "inválida", "(a|-b|c)", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: três (v6 lê '|')."),
    Caso("I8", "inválida", "()", "—", "REJEITA", REJEITA,
         "Quantidade incorreta de literais: cláusula vazia (v1 lê ')')."),
    Caso("I9", "inválida", "(ab|c)", "—", "REJEITA", REJEITA,
         "Malformada: nome de variável com duas letras; cada variável é uma única letra (v3 lê 'b')."),
    Caso("I10", "inválida", "(-|a)", "—", "REJEITA", REJEITA,
         "Malformada: negação sem variável (v2 lê '|')."),
    Caso("I11", "inválida", "(--a|b)", "—", "REJEITA", REJEITA,
         "Malformada: negação duplicada (v2 lê '-')."),
    Caso("I12", "inválida", "(a|-b))", "—", "REJEITA", REJEITA,
         "Malformada: ')' excedente (v7 lê ')')."),
    Caso("I13", "inválida", "", "ε", "REJEITA", REJEITA,
         "Entrada vazia: pela convenção adotada, ε ∉ L2SAT (m ≥ 1); q0 lê B."),
    Caso("I14", "inválida", "(a|-b )", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: o espaço ∉ Σ."),
    Caso("I15", "inválida", "(a|a)_(-a|-a)", "—", "ValueError", None,
         "O branco B não pode fazer parte da entrada: o construtor recusa a palavra."),
    Caso("I16", "inválida", "(A|b)", "—", "REJEITA", SEM_TRANSICAO,
         "Símbolo não permitido: letra maiúscula ∉ Σ (as variáveis são só a–z)."),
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
        self.assertIn("malformada", executar_palavra("(a)").motivo)
        self.assertIn("insatisfatível", executar_palavra("(a|a)(-a|-a)").motivo)
        self.assertIn("fora de Σ", executar_palavra("(2|a)").motivo)
        self.assertIn("satisfatível", executar_palavra("(a|a)").motivo)
# %% Testes da definição formal


# ---------------------------------------------------------------------------
# 2. Definição formal (7-upla)
# ---------------------------------------------------------------------------
class TestDefinicaoFormal(unittest.TestCase):
    def test_verificacao_estrutural(self):
        self.assertEqual(definicao.verificar_estrutura(), [])

    def test_componentes(self):
        self.assertEqual(len(definicao.Q), 313)
        self.assertEqual(set(definicao.SIGMA), set("()|-abcdefghijklmnopqrstuvwxyz"))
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
        aceita, passos, fita = TuringMachine("(a|a)").execute()
        self.assertIsInstance(aceita, bool)
        self.assertIsInstance(passos, int)
        self.assertIsInstance(fita, list)

    def test_step_conta_um_passo_por_transicao(self):
        mt = TuringMachine("(a|-a)")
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
                w = "".join(rng.choice("()|-ab") for _ in range(rng.randint(0, 12)))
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
        for w in ["(a|a)", "(a|-b)(b|c)", gerar_instancia("aleatoria", 8, 6, 1).palavra]:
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
        direto = TuringMachine("(a|a)(-a|-a)")
        _, passos_direto, fita_direta = direto.execute()
        mt = TuringMachine("(a|a)(-a|-a)")
        aceita, passos, _ = mt.execute(step_limit=100)
        self.assertEqual((aceita, passos, mt.status), (False, 100, INTERROMPIDA))
        aceita, passos, fita = mt.execute()
        self.assertEqual((aceita, passos, fita, mt.status), (False, passos_direto, fita_direta, REJEITA))

    def test_execucao_deterministica(self):
        w = gerar_instancia("aleatoria", 6, 8, 3).palavra
        resultados = {TuringMachine(w).execute() [1] for _ in range(10)}
        self.assertEqual(len(resultados), 1)

    def test_historico(self):
        mt = TuringMachine("(a|a)", registrar_historico=True, limite_historico=5)
        aceita, passos, _ = mt.execute()
        self.assertTrue(aceita)
        self.assertEqual(len(mt.historico), 5)
        self.assertTrue(mt.historico_truncado)
        self.assertEqual(mt.historico[0], (1, "q0", 0, "(", "(", "R", "v1"))
        self.assertEqual(passos, TuringMachine("(a|a)").execute()[1])

    def test_fita_final_sem_brancos_nas_pontas(self):
        _, _, fita = TuringMachine("(a|a)").execute()
        self.assertNotEqual(fita[0], definicao.BRANCO)
        self.assertNotEqual(fita[-1], definicao.BRANCO)

    def test_todas_as_letras_funcionam(self):
        """Cada uma das 26 letras, positiva e negada, é tratada igualmente pela máquina."""
        for x in definicao.LETRAS:
            with self.subTest(letra=x):
                self.assertTrue(executar_palavra(f"({x}|-{x})").aceita)
                self.assertTrue(executar_palavra(f"({x}|{x})").aceita)
                self.assertFalse(executar_palavra(f"({x}|{x})(-{x}|-{x})").aceita)
                self.assertFalse(executar_palavra(f"(-{x}|-{x})({x}|{x})").aceita)

    def test_fita_final_da_aceitacao_esta_limpa(self):
        """Ao aceitar, nenhuma marca de disparo ou condenação resta: só delimitadores 'n' e o marcador #Q."""
        rng = random.Random(21)
        vistas = 0
        for s in range(120):
            w = gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 8), rng.randint(2, 10), s).palavra
            r = executar_palavra(w)
            if not r.aceita:
                continue
            vistas += 1
            for x in r.fita_final:
                if definicao.eh_delimitador(x):
                    self.assertEqual(definicao.partes_delim(x)[1:], ("n", ""), (w, x))
            self.assertEqual(r.fita_final[0], definicao.MARCADOR_FASE3)
        self.assertGreater(vistas, 20)

    def test_limite_de_passos_dos_experimentos_e_cota_valida(self):
        """O limite dos experimentos é o dobro de uma cota superior: nenhuma execução passa de metade dele."""
        try:
            from experimentos import limite_teorico
        except ImportError:
            self.skipTest("experimentos.py ainda não foi gravado (no notebook, ele vem na seção 5)")
        rng = random.Random(33)
        for s in range(200):
            inst = gerar_instancia(rng.choice(FAMILIAS), rng.randint(1, 12), rng.randint(2, 16), s)
            r = executar_palavra(inst.palavra, 10**9)
            self.assertLessEqual(r.passos, limite_teorico(inst.tamanho, inst.m) // 2, inst.palavra)

    def test_pior_caso_cubico_anel_repetido(self):
        """Num anel de implicações com cláusulas repetidas, T(N) fica perto de 0,18·N³ (o limite O(N³) é atingido)."""
        base = ["(-a|b)", "(-b|c)", "(-c|d)", "(-d|a)"]
        razoes = []
        for m in (20, 40):
            w = "".join(base[i % 4] for i in range(m))
            r = executar_palavra(w, 10**9)
            self.assertTrue(r.aceita)
            razoes.append(r.passos / len(w) ** 3)
        for razao in razoes:
            self.assertTrue(0.15 < razao < 0.22, razoes)

    def test_branco_na_entrada_e_recusado(self):
        with self.assertRaises(ValueError):
            TuringMachine("(a|a)_")
# %% Testes da codificação e do gerador


# ---------------------------------------------------------------------------
# 4. Codificação e gerador de instâncias
# ---------------------------------------------------------------------------
class TestCodificacao(unittest.TestCase):
    def test_codificar_e_decodificar(self):
        phi = formula_de_inteiros([[1, -2], [2, 3]])
        w = codificar(phi)
        self.assertEqual(w, "(a|-b)(b|c)")
        self.assertEqual(decodificar(w), phi)
        self.assertEqual(formula_para_texto(phi), "(a ∨ ¬b) ∧ (b ∨ c)")

    def test_erros_de_construcao(self):
        with self.assertRaises(ValueError):
            codificar([])
        with self.assertRaises(ValueError):
            formula_de_inteiros([[1, 2, 3]])
        with self.assertRaises(ValueError):
            formula_de_inteiros([[0, 1]])
        with self.assertRaises(ValueError):
            formula_de_inteiros([[27, 1]])            # só há 26 letras
        with self.assertRaises(ValueError):
            decodificar("(a)")

    def test_validador_concorda_com_expressao_regular(self):
        rng = random.Random(9)
        for _ in range(3000):
            w = "".join(rng.choice("()|-abc") for _ in range(rng.randint(0, 16)))
            self.assertEqual(validar_entrada(w)[0], eh_bem_formada(w), w)


class TestGerador(unittest.TestCase):
    def test_reprodutivel(self):
        for fam in FAMILIAS:
            for negativos in (None, 9):
                a = gerar_lote(fam, 7, 9, 5, semente_base=100, negativos=negativos)
                b = gerar_lote(fam, 7, 9, 5, semente_base=100, negativos=negativos)
                self.assertEqual([x.palavra for x in a], [x.palavra for x in b])

    def test_tamanho_exato_com_negativos(self):
        """Com `negativos = t`, toda instância de (n, m) tem |w| = 5m + t, como pede o enunciado."""
        for fam in FAMILIAS:
            for n, m in ((2, 2), (7, 9), (26, 31), (26, 60)):
                lote = gerar_lote(fam, n, m, 6, semente_base=7, negativos=m)
                with self.subTest(familia=fam, n=n, m=m):
                    self.assertEqual({x.tamanho for x in lote}, {6 * m})
                    self.assertEqual({x.palavra.count("-") for x in lote}, {m})
                    self.assertTrue(all(eh_bem_formada(x.palavra) for x in lote))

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
        with self.assertRaises(ValueError):
            gerar_instancia("aleatoria", 27, 3, 0)       # só há 26 letras
        with self.assertRaises(ValueError):
            gerar_instancia("aleatoria", 3, 3, 0, negativos=7)   # no máximo 2m = 6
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

    def test_mt_concorda_com_a_forca_bruta_em_todas_as_formulas_pequenas(self):
        """Exaustivo: toda sequência de até 3 cláusulas sobre 2 variáveis e de até 2 cláusulas sobre 3 variáveis."""
        import itertools
        total = 0
        for n, m_max in ((2, 3), (3, 2)):
            literais = [(v, s) for v in "abc"[:n] for s in (True, False)]
            clausulas = [(x, y) for x in literais for y in literais]
            for m in range(1, m_max + 1):
                for formula in itertools.product(clausulas, repeat=m):
                    palavra = codificar(list(formula))
                    esperado = satisfativel_forca_bruta(list(formula))
                    r = executar_palavra(palavra, 10**7)
                    self.assertEqual((r.status != INTERROMPIDA, r.aceita), (True, esperado), palavra)
                    total += 1
        self.assertEqual(total, 16 + 256 + 4096 + 36 + 1296)

    def test_mt_concorda_com_scc_em_instancias_maiores(self):
        rng = random.Random(12)
        palavras = [gerar_instancia(rng.choice(FAMILIAS), rng.randint(8, 16), rng.randint(8, 20), s).palavra
                    for s in range(40)]
        resumo = comparar_com_mt(palavras, forca_bruta_ate=0)
        self.assertEqual(resumo["concordam"], resumo["total"])

    def test_mt_rejeita_palavras_aleatorias_malformadas(self):
        rng = random.Random(13)
        for _ in range(1500):
            w = "".join(rng.choice("()|-abc") for _ in range(rng.randint(0, 14)))
            self.assertEqual(executar_palavra(w).aceita, decidir_referencia(w) is True, w)


if __name__ == "__main__":
    unittest.main(verbosity=2)
