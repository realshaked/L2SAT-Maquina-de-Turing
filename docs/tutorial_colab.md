# Tutorial — Executar o projeto no Google Colab

> Para quem nunca usou o Colab. Os menus aparecem em português quando a conta Google está em
> português; entre parênteses, o nome em inglês.

---

## 1. O que é o Colab

O **Google Colab** é um Jupyter Notebook que roda nos servidores do Google: basta um navegador e uma
conta Google, sem instalar nada. Um notebook mistura **células de texto** (Markdown), **células de
código** (Python) e as **saídas** do código (textos, tabelas, gráficos).

Cada sessão do Colab usa uma máquina temporária. Os arquivos criados nela, na pasta `/content`, são
**apagados** quando a sessão termina. O notebook em si fica salvo no Google Drive ou no GitHub.

---

## 2. Acessar o Colab

1. Acesse **https://colab.research.google.com**.
2. Entre com sua conta Google (o botão **Fazer login** fica no canto superior direito).

---

## 3. Abrir o notebook do projeto

Há três maneiras. A primeira é a mais simples.

**a) Pelo selo do README.** Na página do repositório no GitHub, clique em **Abrir no Colab**
(*Open in Colab*).

**b) Pelo menu do Colab.**
1. **Arquivo → Abrir notebook** (*File → Open notebook*).
2. Na aba **GitHub**, digite `realshaked` e pressione Enter.
3. Escolha o repositório `realshaked/L2SAT-Maquina-de-Turing`, o ramo `main` e o arquivo
   `notebook/L2SAT_Maquina_de_Turing.ipynb`.

**c) Pelo arquivo no computador.** **Arquivo → Fazer upload de notebook** (*File → Upload notebook*) e
escolha o `.ipynb` da pasta `notebook/`.

Para criar um notebook novo, do zero: **Arquivo → Novo notebook** (*File → New notebook*).

---

## 4. Células de texto e de código

| Ação | Como |
|---|---|
| Inserir célula de código | botão **+ Código** (*+ Code*) ou **Inserir → Célula de código** |
| Inserir célula de texto (Markdown) | botão **+ Texto** (*+ Text*) ou **Inserir → Célula de texto** |
| Executar a célula selecionada | botão ▶ à esquerda da célula, ou `Shift+Enter` |
| Editar uma célula de texto | clique duas vezes nela |
| Mover ou apagar uma célula | ícones de seta e lixeira no canto superior direito da célula |

Nas células de texto, `#` faz um título, `**negrito**` faz negrito, `` `código` `` formata como código
e `$x^2$` escreve fórmulas matemáticas.

---

## 5. Instalar dependências

Este projeto **não precisa de instalação** no Colab: `numpy`, `pandas` e `matplotlib` já vêm
instalados. A segunda célula de código do notebook mostra as versões encontradas.

Se um projeto precisar de uma biblioteca que falta, instale-a numa célula de código:

```python
%pip install nome-da-biblioteca
```

O `%pip` instala no ambiente do próprio notebook. A instalação vale só para a sessão atual.

---

## 6. Executar o notebook inteiro

1. **Ambiente de execução → Executar tudo** (*Runtime → Run all*), ou `Ctrl+F9`.
2. Se aparecer o aviso "Este notebook não foi criado pelo Google", clique em **Executar assim mesmo**
   (*Run anyway*). O aviso aparece em todo notebook aberto do GitHub.
3. Acompanhe pelo ícone ao lado de cada célula: um círculo girando significa que ela está em
   execução; um número entre colchetes, que ela terminou.

**Tempo esperado:** de 15 a 30 minutos, com o padrão `MODO = "completo"`, que repete o experimento
inteiro (cerca de 14 minutos num computador comum). Com `MODO = "carregar"` ou `"rapido"` leva de 1 a 3
minutos. As outras partes mais demoradas são os testes (seção 4.1) e a comparação com a referência (4.3).

O notebook não precisa de GPU. O ambiente padrão (CPU) é suficiente.

---

## 7. Verificar se os testes passaram

Na seção **4.1 Execução dos testes**, a saída da célula de testes deve terminar com:

```
Ran 39 tests in ...s

OK (skipped=3)
RESULTADO: todos os testes passaram ✓
```

- Cada teste aparece como um ponto (`.`); os pulados, como `s`.
- `skipped=3` é esperado no Colab: dois testes comparam a máquina com arquivos da pasta `docs/` do
  repositório, que não existe no Colab, e um usa o módulo `experimentos.py`, que só é gravado na
  seção 5. No computador, com o repositório completo, os 39 testes rodam e não há nenhum pulado.
- Se algum teste falhar, aparece `FAILED` e o detalhe do erro. Nesse caso, rode **Executar tudo**
  de novo: os testes dependem das células anteriores.

Na seção **4.2**, a tabela de casos deve mostrar `31 de 31 casos com o resultado esperado`.

---

## 8. Executar os experimentos

Na seção **5.3 Dados do experimento**, a célula com `MODO = "completo"` define de onde vêm os dados:

| Valor de `MODO` | O que acontece | Tempo |
|---|---|---|
| `"completo"` (padrão) | roda o experimento inteiro (18.000 execuções); passos e expoentes saem iguais aos do experimento original, só os tempos em segundos mudam | cerca de 14 minutos ou mais |
| `"carregar"` | baixa do GitHub o CSV do experimento completo (18.000 execuções) e analisa | segundos |
| `"rapido"` | roda uma versão reduzida: 30 tamanhos, 4 instâncias, 1 execução | poucos minutos |

Para mudar, edite a célula (por exemplo, `MODO = "carregar"`) e execute-a junto com as seguintes: com a
célula selecionada, use no menu **Ambiente de execução** a opção que executa a célula atual e as
seguintes (*Run after*, em inglês).

Sobre o modo `"completo"`: sessões gratuitas do Colab podem ser desconectadas após um período de
inatividade ou depois de algumas horas, e a desconexão apaga os resultados da sessão. Mantenha a aba
aberta e, ao terminar, baixe o CSV gerado (Seção 9). Para não esperar, use `MODO = "carregar"`, que
baixa os resultados do repositório (eles precisam estar publicados lá com a versão atual do trabalho).

No modo `"carregar"`, se o download do CSV falhar (por exemplo, sem internet ou com o repositório
privado), o notebook avisa e roda automaticamente a versão `"rapido"`.

---

## 9. Salvar e baixar

| Para | Como |
|---|---|
| Salvar uma cópia editável no seu Google Drive | **Arquivo → Salvar uma cópia no Drive** (*Save a copy in Drive*) |
| Baixar o notebook (com as saídas) | **Arquivo → Fazer download → Baixar o .ipynb** (*File → Download → Download .ipynb*) |
| Baixar um arquivo gerado (por exemplo, um CSV) | painel **Arquivos** (ícone de pasta, à esquerda) → clique com o botão direito no arquivo → **Fazer download** |

Um notebook aberto do GitHub é somente leitura até você salvar uma cópia. O Colab avisa ao tentar
salvar.

---

## 10. Conectar o Colab ao GitHub e enviar a versão final

1. **Arquivo → Salvar uma cópia no GitHub** (*File → Save a copy in GitHub*).
2. Na primeira vez, o Colab pede autorização. Na janela do GitHub, clique em **Authorize
   googlecolab**. Para repositórios privados, marque também **Incluir repositórios privados**
   (*Include private repos*).
3. Escolha o repositório `realshaked/L2SAT-Maquina-de-Turing`, o ramo `main` e o caminho
   `notebook/L2SAT_Maquina_de_Turing.ipynb`.
4. Escreva a mensagem do commit (por exemplo, `Atualiza notebook com execução no Colab`). Mantenha
   marcada a opção **Incluir um link para o Colab** (*Include a link to Colaboratory*).
5. Clique em **OK**. O Colab faz o commit diretamente no GitHub.

**Atenção à fonte única.** Neste projeto, o notebook é gerado a partir de `src/` e `docs/`. Mudanças
feitas no código **dentro do Colab** não chegam a `src/`, e a próxima regeneração do notebook as
desfaz. Use o Colab para executar e apresentar; para alterar o código, edite `src/` no computador e
regenere o notebook (`docs/tutorial_github.md`, Seção 6). Se salvar do Colab para o GitHub, faça
`git pull` no computador antes de continuar a trabalhar.

---

## 11. Problemas comuns

| Problema | Solução |
|---|---|
| `ModuleNotFoundError: No module named 'maquina_turing'` | uma célula foi executada antes das que gravam os módulos. Use **Executar tudo** |
| Os arquivos sumiram e as células dão erro | a sessão foi reiniciada e `/content` foi apagada. Use **Executar tudo** de novo |
| "Não foi possível baixar o CSV" na seção 5.3 | o repositório precisa ser público e o endereço em `URL_DADOS` precisa estar correto. O notebook segue com a versão reduzida |
| O Colab não encontra o repositório na aba GitHub | confira se o repositório é público e se o nome do usuário está correto |
| Gráficos não aparecem | execute de novo a célula `ex.estilo_graficos()` e as células dos gráficos |
