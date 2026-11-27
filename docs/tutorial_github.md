# Tutorial — Publicar o projeto no GitHub

> Para quem nunca publicou um projeto. Os nomes de botões do GitHub estão em inglês, como aparecem no
> site.

---

## 0. Git e GitHub: qual a diferença?

- **Git** é um programa instalado no seu computador que registra o histórico do projeto. Cada
  "fotografia" do projeto é um **commit**, com data, autor e mensagem.
- **GitHub** é um site que guarda uma cópia desse histórico na internet (o **repositório remoto**),
  para compartilhar com o professor e com o grupo.
- **Enviar** os commits do computador para o GitHub é fazer um **push**. **Trazer** as mudanças do
  GitHub para o computador é fazer um **pull**.

---

## 1. Criar uma conta no GitHub (se ainda não tiver)

1. Acesse **https://github.com** e clique em **Sign up**.
2. Informe e-mail, senha e nome de usuário. O nome de usuário aparece nos links do projeto; neste
   trabalho é `realshaked`.
3. Confirme o e-mail com o código que o GitHub enviar.

---

## 2. Criar o repositório

1. Já conectado, clique no **+** no canto superior direito e depois em **New repository**.
2. Preencha:
   - **Repository name:** `L2SAT-Maquina-de-Turing`. Use exatamente esse nome, porque os links do
     README e do notebook dependem dele.
   - **Description:** `Máquina de Turing que decide L2SAT (2-SAT satisfatível), com análise empírica
     de complexidade`.
   - **Public**: escolha público. Assim, o professor acessa sem convite, o Colab abre o notebook
     direto do GitHub e o notebook consegue baixar os dados do experimento.
3. **Não marque** "Add a README file", ".gitignore" nem "license". O projeto já tem esses arquivos;
   se o GitHub criar outros, o primeiro envio vai dar conflito (ver a Seção 7).
4. Clique em **Create repository**. O GitHub mostra uma página com o endereço do repositório:
   `https://github.com/realshaked/L2SAT-Maquina-de-Turing.git`.

---

## 3. Enviar os arquivos

Há dois caminhos. O **caminho A (Git)** é o recomendado: ele preserva o histórico e respeita o
`.gitignore`.

### Caminho A — pelo Git (recomendado)

O projeto já está pronto para envio: a pasta é um repositório Git e o primeiro commit já foi feito
neste computador. Abra o **PowerShell** (ou o terminal do VS Code) na pasta do projeto e execute, um
de cada vez:

```powershell
git status
```
Mostra a situação da pasta. Deve aparecer `nothing to commit, working tree clean`.

```powershell
git log --oneline
```
Lista os commits já feitos, um por linha.

```powershell
git remote add origin https://github.com/realshaked/L2SAT-Maquina-de-Turing.git
```
Conecta a pasta ao repositório criado no GitHub. `origin` é o apelido padrão do repositório remoto.

```powershell
git push -u origin main
```
Envia os commits do ramo `main` para o GitHub. O `-u` grava a ligação entre o `main` local e o
remoto, de modo que, das próximas vezes, basta `git push`.

**Login.** O GitHub não aceita mais a senha da conta no terminal. No Windows, o Git abre uma janela
do **Git Credential Manager**; clique em **Sign in with your browser** e autorize no navegador. O
login fica salvo para os próximos envios.

Atualize a página do repositório no navegador: os arquivos e o README com os gráficos devem
aparecer.

### Caminho B — pelo site (sem usar o terminal)

1. Na página do repositório vazio, clique em **uploading an existing file** (ou, depois, em
   **Add file → Upload files**).
2. Arraste as pastas e os arquivos do projeto para a página: `notebook`, `src`, `tests`,
   `resultados`, `docs`, `scripts`, `README.md`, `requirements.txt` e `.gitignore`.
3. **Não arraste** a pasta `.claude` nem pastas `__pycache__`. O upload pelo site **não** respeita o
   `.gitignore`.
4. Em **Commit changes**, escreva uma mensagem (por exemplo, `Versão inicial do projeto`) e clique em
   **Commit changes**.

O site aceita no máximo 100 arquivos por envio. Este projeto tem menos que isso.

---

## 4. Fazer commits e atualizar o projeto

Sempre que mudar algo no projeto, o ciclo é o mesmo: **ver, adicionar, registrar, enviar**.

```powershell
git status
```
Lista os arquivos modificados (em vermelho) e os já preparados para commit (em verde).

```powershell
git diff
```
Mostra, linha a linha, o que mudou nos arquivos ainda não preparados. Pressione `q` para sair.

```powershell
git add README.md src/maquina_turing.py
```
Prepara arquivos específicos para o próximo commit (área de preparação, ou *staging*). Para preparar
todas as mudanças da pasta, use `git add .`.

```powershell
git commit -m "Preenche os nomes dos integrantes no README"
```
Registra um commit com as mudanças preparadas. A mensagem deve dizer **o que** mudou.

```powershell
git push
```
Envia os novos commits para o GitHub.

```powershell
git pull
```
Traz para o computador as mudanças feitas por outra pessoa do grupo, pelo site ou pelo Colab. Faça
isso **antes** de começar a editar, para evitar conflitos.

**Exemplo completo:** preencher os nomes dos integrantes.

1. Edite `README.md` e a primeira célula do notebook. No notebook, o jeito certo é editar o texto em
   `scripts/gerar_notebook.py` e regenerar com os comandos da Seção 6.
2. Execute `git status`, `git add .`, `git commit -m "Adiciona integrantes"` e `git push`.

### Resumo dos comandos

| Comando | O que faz |
|---|---|
| `git status` | mostra o que mudou e o que está preparado |
| `git diff` | mostra as mudanças linha a linha |
| `git add <arquivos>` / `git add .` | prepara mudanças para o commit |
| `git commit -m "mensagem"` | registra um commit com as mudanças preparadas |
| `git push` | envia os commits ao GitHub |
| `git pull` | traz as mudanças do GitHub |
| `git log --oneline` | lista os commits |
| `git remote -v` | mostra a qual repositório remoto a pasta está ligada |
| `git clone <endereço>` | baixa uma cópia completa de um repositório (para um colega começar a trabalhar) |

---

## 5. Obter e compartilhar os links

| Para quê | Link |
|---|---|
| Página do repositório (para o professor) | `https://github.com/realshaked/L2SAT-Maquina-de-Turing` |
| Abrir o notebook direto no Colab | `https://colab.research.google.com/github/realshaked/L2SAT-Maquina-de-Turing/blob/main/notebook/L2SAT_Maquina_de_Turing.ipynb` |
| Clonar o repositório | `https://github.com/realshaked/L2SAT-Maquina-de-Turing.git` (botão verde **Code**) |

O selo **Abrir no Colab**, no topo do README e do notebook, já aponta para o segundo link. A regra
geral para qualquer notebook é trocar `https://github.com/` por
`https://colab.research.google.com/github/` no endereço do arquivo `.ipynb`.

---

## 6. Regenerar o notebook antes de enviar

O notebook é gerado a partir de `src/`, `tests/` e `docs/`. Depois de mudar qualquer um deles:

```powershell
python scripts/gerar_notebook.py
```

```powershell
python scripts/executar_notebook.py
```

O segundo comando executa o notebook do início ao fim (cerca de 1 minuto), grava as saídas e confere
que o código do notebook é idêntico ao de `src/`. Depois, faça o commit normalmente.

---

## 7. Adicionar os colegas do grupo

**Settings → Collaborators → Add people** e digite o usuário de cada colega. Eles recebem um convite
por e-mail e, ao aceitar, podem fazer `git push` no repositório.

---

## 8. Problemas comuns

| Mensagem | Causa | Solução |
|---|---|---|
| `remote origin already exists` | a pasta já está ligada a um remoto | `git remote set-url origin https://github.com/realshaked/L2SAT-Maquina-de-Turing.git` |
| `! [rejected] main -> main (fetch first)` | o repositório do GitHub tem commits que o computador não tem (por exemplo, um README criado pelo site) | `git pull --rebase origin main` e depois `git push` |
| `Authentication failed` / pede senha | o GitHub não aceita a senha da conta no terminal | use o login pelo navegador do Git Credential Manager, ou crie um *Personal Access Token* em **Settings → Developer settings** |
| `src refspec main does not match any` | ainda não há nenhum commit | faça `git add .` e `git commit -m "..."` antes do push |
| arquivos `__pycache__` aparecem no `git status` | o `.gitignore` foi apagado ou alterado | restaure o `.gitignore` do projeto |
