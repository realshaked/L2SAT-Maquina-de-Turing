"""
Executa notebook/L2SAT_Maquina_de_Turing.ipynb do início ao fim, SEM Jupyter, e grava as
saídas (textos, tabelas e figuras) no próprio arquivo.

Por padrão, a execução acontece numa pasta temporária que imita o Colab: uma pasta vazia,
com apenas resultados/dados_experimentais.csv copiado (como se tivesse sido baixado do
GitHub). Assim, as células %%writefile não reescrevem os arquivos do repositório. Ao final,
o script confere que os módulos gravados pelo notebook são idênticos aos de src/ e tests/.

Suporta somente o que este notebook usa: células Markdown e Python, a mágica %%writefile
(com -a e expansão de {expressão}), exibição da última expressão da célula (DataFrames em
HTML), figuras do matplotlib e captura de stdout/stderr. No Colab, basta "Executar tudo".

Uso (na raiz do projeto):  python scripts/executar_notebook.py
"""
import ast
import base64
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import traceback

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTEBOOK = os.path.join(RAIZ, "notebook", "L2SAT_Maquina_de_Turing.ipynb")


def linhas(texto: str):
    partes = texto.split("\n")
    return [p + "\n" for p in partes[:-1]] + ([partes[-1]] if partes[-1] else [])


class Saidas:
    """Acumula as saídas de uma célula na ordem em que são produzidas."""

    def __init__(self):
        self.lista = []
        self.nome_pendente, self.pendente = None, io.StringIO()

    def fluxo(self, nome):
        saidas = self

        class Fluxo(io.TextIOBase):
            def write(self, s):
                if saidas.nome_pendente not in (None, nome):   # mantém a ordem real entre stdout e stderr
                    saidas.descarregar()
                saidas.nome_pendente = nome
                saidas.pendente.write(s)
                return len(s)

            def flush(self):
                pass
        return Fluxo()

    def descarregar(self):
        texto = self.pendente.getvalue()
        if texto:
            self.lista.append({"output_type": "stream", "name": self.nome_pendente, "text": linhas(texto)})
        self.nome_pendente, self.pendente = None, io.StringIO()

    def objeto(self, obj, contagem=None):
        self.descarregar()
        dados = {"text/plain": linhas(repr(obj))}
        if hasattr(obj, "_repr_html_"):
            html = obj._repr_html_()
            if html:
                dados["text/html"] = linhas(html)
        saida = {"data": dados, "metadata": {}}
        if contagem is None:
            saida["output_type"] = "display_data"
        else:
            saida.update({"output_type": "execute_result", "execution_count": contagem})
        self.lista.append(saida)

    def figuras(self):
        self.descarregar()
        for num in plt.get_fignums():
            fig = plt.figure(num)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", dpi=fig.dpi)
            largura, altura = fig.get_size_inches() * fig.dpi
            self.lista.append({"output_type": "display_data", "metadata": {},
                               "data": {"image/png": base64.b64encode(buf.getvalue()).decode("ascii"),
                                        "text/plain": [f"<Figure size {largura:.0f}x{altura:.0f} with "
                                                       f"{len(fig.axes)} Axes>"]}})
            plt.close(fig)


def executar_codigo(fonte: str, ns: dict, saidas: Saidas, contagem: int) -> None:
    primeira, _, corpo = fonte.partition("\n")
    if primeira.startswith("%%writefile"):
        argumentos = primeira.split()[1:]
        anexar = argumentos[0] == "-a"
        caminho = argumentos[-1]
        caminho = re.sub(r"\{([^}]+)\}", lambda m: str(eval(m.group(1), ns)), caminho)
        existe = os.path.exists(caminho)
        with open(caminho, "a" if anexar else "w", encoding="utf-8") as f:
            f.write(corpo if corpo.endswith("\n") else corpo + "\n")
        acao = "Appending to" if anexar else ("Overwriting" if existe else "Writing")
        print(f"{acao} {os.path.relpath(caminho).replace(os.sep, '/')}")   # caminho relativo: sem dados da máquina
        return
    arvore = ast.parse(fonte)
    ultima = arvore.body[-1] if arvore.body and isinstance(arvore.body[-1], ast.Expr) else None
    corpo_exec = arvore.body[:-1] if ultima else arvore.body
    exec(compile(ast.Module(body=corpo_exec, type_ignores=[]), "<célula>", "exec"), ns)
    if ultima is not None:
        valor = eval(compile(ast.Expression(ultima.value), "<célula>", "eval"), ns)
        if valor is not None:
            saidas.objeto(valor, contagem)


def main() -> None:
    with open(NOTEBOOK, encoding="utf-8") as f:
        nb = json.load(f)

    trabalho = tempfile.mkdtemp(prefix="l2sat_colab_")
    os.makedirs(os.path.join(trabalho, "resultados"))
    shutil.copy(os.path.join(RAIZ, "resultados", "dados_experimentais.csv"), os.path.join(trabalho, "resultados"))
    diretorio_original = os.getcwd()
    os.chdir(trabalho)

    ns = {"__name__": "__main__"}
    saidas_atuais = [None]
    ns["display"] = lambda *objs: [saidas_atuais[0].objeto(o) for o in objs]
    plt.show = lambda *a, **k: saidas_atuais[0].figuras()

    contagem, inicio_total = 0, time.perf_counter()
    try:
        for celula in nb["cells"]:
            if celula["cell_type"] != "code":
                continue
            contagem += 1
            fonte = "".join(celula["source"])
            saidas = Saidas()
            saidas_atuais[0] = saidas
            inicio = time.perf_counter()
            with contextlib.redirect_stdout(saidas.fluxo("stdout")), contextlib.redirect_stderr(saidas.fluxo("stderr")):
                try:
                    executar_codigo(fonte, ns, saidas, contagem)
                    erro = None
                except Exception as e:  # registra o erro e interrompe, como o Jupyter
                    erro = e
                    traceback.print_exc()
            saidas.figuras()
            saidas.descarregar()
            celula["outputs"] = saidas.lista
            celula["execution_count"] = contagem
            titulo = fonte.split("\n")[0][:70]
            print(f"[{contagem:3d}] {time.perf_counter() - inicio:6.1f} s  {titulo}")
            if erro is not None:
                print("".join(o.get("text", "") if isinstance(o.get("text"), str) else "".join(o.get("text", []))
                              for o in saidas.lista if o["output_type"] == "stream"))
                raise SystemExit(f"Erro na célula {contagem}: {erro!r}")
    finally:
        os.chdir(diretorio_original)

    # Os módulos gravados pelo notebook devem ser idênticos aos do repositório.
    diferentes = []
    for pasta in ("src", "tests"):
        for nome in sorted(os.listdir(os.path.join(trabalho, pasta))):
            if not nome.endswith(".py"):
                continue
            with open(os.path.join(trabalho, pasta, nome), encoding="utf-8") as f:
                escrito = f.read().rstrip("\n")
            with open(os.path.join(RAIZ, pasta, nome), encoding="utf-8") as f:
                original = f.read().rstrip("\n")
            if escrito != original:
                diferentes.append(f"{pasta}/{nome}")
    if diferentes:
        raise SystemExit(f"Módulos do notebook diferentes do repositório: {diferentes}")

    with open(NOTEBOOK, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    shutil.rmtree(trabalho, ignore_errors=True)
    print(f"\nNotebook executado em {time.perf_counter() - inicio_total:.0f} s ({contagem} células de código); "
          f"módulos idênticos aos de src/ e tests/; saídas gravadas em {os.path.relpath(NOTEBOOK, RAIZ)}")


if __name__ == "__main__":
    main()
