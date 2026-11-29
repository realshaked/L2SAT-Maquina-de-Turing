# Auditoria Final — Conferência dos Requisitos

> **Etapa 9 do projeto.** Cada requisito do enunciado, conferido contra a versão final (enxuta) do
> notebook. As referências "nb" indicam seções do notebook; "docs" indica os textos completos de cada
> etapa, usados como material de apoio.

Legenda: ✓ atendido · ⏳ depende de uma ação dos integrantes (Seção 4).

## 1. Requisitos do enunciado do professor

| Requisito do professor | Onde foi atendido | Status |
|---|---|---|
| Codificação ⟨O⟩ do objeto (a fórmula), só com literais a–z (permitido pelo professor) e negação `-` | nb 2.1; docs/etapa2 §3 | ✓ |
| Problema como linguagem L | nb 2.2; docs/etapa2 §4 | ✓ |
| Estratégia de solução | nb 2.3 (comparação de estratégias, teorema, estratégia da MT); demonstrações em docs/etapa2 §6–7 | ✓ |
| Definição de alto nível da MT | nb 2.4; docs/etapa3 §1 | ✓ |
| 7-upla (Q, Σ, Γ, δ, q0, B, F) | nb 2.5; `src/delta_l2sat.py` | ✓ |
| Descrição dos estados e de seu propósito | nb 2.5, tabela de estados gerada do código | ✓ |
| Alfabetos de entrada Σ e da fita Γ | nb 2.1 e 2.5 (tabela de Γ) | ✓ |
| Descrição da função de transição δ | nb 2.5 (76 regras); `docs/delta_l2sat_completa.csv` (9.199 transições) | ✓ |
| Diagrama de estados (opcional) | nb 2.7 | ✓ |
| Template `TuringMachine` (`delta`, `__init__`, `step`, `execute`) | nb 3.1; `src/maquina_turing.py` | ✓ |
| Fita infinita com lista expansível | nb 3.1; testes de expansão da fita | ✓ |
| Contador de passos (cada transição conta 1) | nb 3.1; teste específico | ✓ |
| Detecção de laços (limite configurável) | nb 3.1 e 3.3; teste com máquina que nunca para | ✓ |
| Função para gerar instâncias automáticas | nb 3.2; `src/gerador_instancias.py` | ✓ |
| Testes: instâncias pequenas, malformadas, casos óbvios | nb 4.1–4.3 (39 testes; casos A, R e I com justificativa) | ✓ |
| Gerador de instâncias de tamanho n | nb 5.2 (tabela dos 30 tamanhos) | ✓ |
| ≥ 20 instâncias de ≥ 30 tamanhos de palavra | 20 × 30 em cada uma das 3 séries | ✓ |
| 10 execuções por tamanho | 10 por instância (200 por tamanho); determinismo conferido | ✓ |
| Gráfico passos × tamanho com barras de erro | nb 5.4 (Gráfico 1) | ✓ |
| Identificar o padrão | nb 5.5 e 6: polinomial, entre N^2,27 e N^2,79 | ✓ |
| Tabela comparativa teórica × empírica | nb 5.8; docs/etapa6 §5 | ✓ |
| Notebook: seções 1 a 7 (e 8. Referências) | conferido automaticamente | ✓ |
| Markdown antes de cada seção de código | conferido: as 29 células de código têm Markdown antes | ✓ |
| Código documentado; gráficos com títulos e legendas | docstrings e comentários; 4 gráficos e diagrama | ✓ |
| Referências bibliográficas | nb 8 (dados conferidos) | ✓ |
| Grupo de até 3 integrantes | README e lista `INTEGRANTES` | ⏳ preencher |

## 2. Requisitos adicionais do prompt

| Requisito | Onde | Status |
|---|---|---|
| Exemplos SAT/UNSAT, palavras válidas e inválidas, papel dos símbolos | nb 2.1; docs/etapa2 §2–3 | ✓ |
| Grafo de implicação, SCC (Kosaraju/Tarjan), condição de insatisfatibilidade | nb 2.3; docs/etapa2 §6 | ✓ |
| Representação das estruturas auxiliares na fita; discussão sobre várias fitas | nb 2.4; docs/etapa2 §7.7–7.9 | ✓ |
| Aceitação, rejeição, entradas malformadas, configurações sem transição | nb 2.6; docs/etapa3 §3 | ✓ |
| Funções auxiliares (codificar, validar, interpretar, exibir fita) e histórico | nb 3.2–3.3 | ✓ |
| Testes com entrada, esperado, obtido e justificativa | nb 4.2; docs/etapa5 §3 | ✓ |
| Validação independente com algoritmo convencional | nb 4.3; `src/algoritmo_referencia.py` | ✓ |
| Gerador com semente; proporção SAT/UNSAT; aleatórias e construídas | nb 5.1; 3 séries | ✓ |
| Instâncias × execuções; execuções interrompidas | nb 5.1 e 5.3 | ✓ |
| Gráfico 2 (curvas de referência) e Gráfico 3 (tempo) | nb 5.5 e 5.6 | ✓ |
| Diferenças entre complexidade teórica e empírica; custo da fita | nb 5.7 e 6; docs/etapa6 §4 | ✓ |
| README, requirements, estrutura de pastas, tutoriais de GitHub e Colab | raiz; `docs/tutorial_*.md` | ✓ |
| Publicação no GitHub | repositório criado; falta torná-lo público e enviar a versão final | ⏳ |

## 3. Verificações automáticas da versão final

| Verificação | Resultado |
|---|---|
| Testes (`python -m unittest discover -s tests`) | 39 testes passando |
| Estrutura da 7-upla | OK: 313 estados, 49 símbolos, 9.199 transições |
| Tabelas da definição formal × código | idênticas (um teste falha se divergirem) |
| Notebook gerado e executado do início ao fim | 68 células (29 de código), sem erros; módulos idênticos a `src/` e `tests/` |
| Dados pessoais (caminhos com nome de usuário) | nenhuma ocorrência |

## 4. Pendências dos integrantes

1. Preencher os integrantes no `README.md` e em `INTEGRANTES` (`scripts/gerar_notebook.py`) e
   regenerar o notebook (`python scripts/gerar_notebook.py` e `python scripts/executar_notebook.py`).
2. Tornar o repositório `L2SAT-Maquina-de-Turing` público e enviar a versão final (`docs/tutorial_github.md`).
3. No Colab, conferir que a seção 5.3 mostra `execuções: 18000`, ou seja, que os dados foram baixados
   do repositório.
4. Conferir na ficha catalográfica o ano da tradução brasileira de Hopcroft, Motwani e Ullman (citado
   como 2002; uma das fontes consultadas indica 2003).
5. Verificar as regras da disciplina sobre o uso de assistentes de IA.
6. Confirmar com o professor que a negação escrita com o prefixo `-` é aceita: ele permitiu usar só
   literais a–z, mas a forma de escrever a negação não foi definida.
