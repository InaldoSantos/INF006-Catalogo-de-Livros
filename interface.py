"""Interface grafica do Catalogo de Livros da INF006.

Etapa 3: janela Tkinter com tabela, cadastro, exclusao e ordenacao.
Ordenar e excluir nao sao feitos em Python: a interface monta o vetor
de structs no formato do C e chama ordenarCatalogo e removerLivro da
biblioteca compilada do catalogo.c, via ctypes. O Python cuida da tela,
da validacao do cadastro e da confirmacao da exclusao.

Decisoes fechadas com o Inaldo em 28/12/2026: a janela abre com os 5
livros de exemplo, o catalogo vive so em memoria nesta etapa e a DLL e
compilada antes, pelo script compilar_dll.bat no Windows.
"""

import math
import os
import tkinter as tk
from ctypes import CDLL, POINTER, Structure, c_char, c_float, c_int
from tkinter import messagebox, ttk

# Livros de exemplo que ja vem na tabela ao abrir, os mesmos da
# demonstracao do catalogo.c, para ordenar e excluir na hora.
LIVROS_EXEMPLO = [
    {"nome": "Dom Casmurro", "preco": 39.90},
    {"nome": "A Hora da Estrela", "preco": 29.90},
    {"nome": "Grande Sertão: Veredas", "preco": 59.90},
    {"nome": "Capitães da Areia", "preco": 34.90},
    {"nome": "Memórias Póstumas de Brás Cubas", "preco": 44.90},
]

# Rotulos da tela ligados aos codigos de criterio do catalogo.c:
# 0 nome crescente, 1 nome decrescente, 2 preco crescente,
# 3 preco decrescente. E esse numero que atravessa o ctypes.
CRITERIOS = [
    ("Nome (crescente)", 0),
    ("Nome (decrescente)", 1),
    ("Preço (crescente)", 2),
    ("Preço (decrescente)", 3),
]


# Espelho exato da struct Livro do catalogo.c: nome com 100 caracteres
# e preco em float. Se os dois desenhos divergirem, o C le lixo.
class LivroC(Structure):
    _fields_ = [("nome", c_char * 100), ("preco", c_float)]


def validar_livro(nome, preco_texto):
    """Valida o cadastro e devolve o livro como dicionario.

    Levanta ValueError com a mensagem para mostrar na tela quando o
    nome esta vazio, nao cabe na struct ou o preco nao e um numero
    maior que zero. Aceita virgula ou ponto no preco.
    """
    nome = nome.strip()
    if not nome:
        raise ValueError("Informe o nome do livro.")
    # A struct guarda 100 bytes e um deles e o terminador da string em
    # C, entao o nome precisa caber em 99 bytes em UTF-8. Contar bytes,
    # e nao letras, porque acento ocupa mais de um byte.
    if len(nome.encode("utf-8")) > 99:
        raise ValueError("O nome é longo demais para o catálogo (máximo de 99 bytes).")

    texto = preco_texto.strip().replace(",", ".")
    try:
        preco = float(texto)
    except ValueError:
        raise ValueError("Informe um preço válido, por exemplo 39,90.") from None
    if not math.isfinite(preco) or preco <= 0:
        raise ValueError("O preço precisa ser maior que zero.")

    return {"nome": nome, "preco": preco}


def livros_para_vetor(livros):
    """Monta o vetor de structs do C a partir da lista do Python."""
    vetor = (LivroC * len(livros))()
    for i, livro in enumerate(livros):
        vetor[i].nome = livro["nome"].encode("utf-8")
        vetor[i].preco = livro["preco"]
    return vetor


def vetor_para_livros(vetor, n):
    """Le de volta os n primeiros livros do vetor do C."""
    livros = []
    for i in range(n):
        livros.append(
            {
                "nome": vetor[i].nome.decode("utf-8"),
                "preco": round(float(vetor[i].preco), 2),
            }
        )
    return livros


class BackendC:
    """Ponte com a biblioteca compilada do catalogo.c.

    Carrega a DLL no Windows ou o .so no Linux, sempre da mesma pasta
    deste arquivo, e declara os tipos das duas funcoes que a interface
    chama, para o ctypes conferir a chamada.
    """

    def __init__(self, caminho_biblioteca=None):
        # Sem caminho informado, procura a biblioteca ao lado da
        # interface: catalogo.dll no Windows, catalogo.so no Linux.
        if caminho_biblioteca is None:
            pasta = os.path.dirname(os.path.abspath(__file__))
            nome = "catalogo.dll" if os.name == "nt" else "catalogo.so"
            caminho_biblioteca = os.path.join(pasta, nome)
        self.caminho = caminho_biblioteca

        # CDLL levanta OSError se o arquivo nao existir ou nao for uma
        # biblioteca valida. Quem chama trata e avisa para compilar.
        biblioteca = CDLL(caminho_biblioteca)

        # int ordenarCatalogo(Livro livros[], int n, int criterio)
        biblioteca.ordenarCatalogo.argtypes = [POINTER(LivroC), c_int, c_int]
        biblioteca.ordenarCatalogo.restype = c_int
        # int removerLivro(Livro livros[], int n, int indice)
        biblioteca.removerLivro.argtypes = [POINTER(LivroC), c_int, c_int]
        biblioteca.removerLivro.restype = c_int
        self._biblioteca = biblioteca

    def ordenar(self, livros, criterio):
        """Ordena a lista chamando o Insertion Sort do C."""
        vetor = livros_para_vetor(livros)
        resultado = self._biblioteca.ordenarCatalogo(vetor, len(livros), criterio)
        if resultado == 0:
            raise ValueError("Critério de ordenação inválido.")
        return vetor_para_livros(vetor, len(livros))

    def remover(self, livros, indice):
        """Remove pelo indice chamando o deslocamento do C.

        Usa o novo tamanho que removerLivro devolve para reconstruir a
        lista, entao quem fecha o buraco no vetor e o backend em C.
        """
        vetor = livros_para_vetor(livros)
        novo_tamanho = self._biblioteca.removerLivro(vetor, len(livros), indice)
        return vetor_para_livros(vetor, novo_tamanho)


class InterfaceCatalogo:
    """Janela principal: tabela, cadastro, exclusao e ordenacao."""

    def __init__(self, janela, backend):
        self.janela = janela
        self.backend = backend
        # Copia dos exemplos, para a lista da tela nao mexer na constante.
        self.livros = [dict(livro) for livro in LIVROS_EXEMPLO]

        janela.title("Catálogo de Livros - INF006")
        janela.minsize(560, 420)

        # Tabela de livros, com rolagem vertical.
        quadro_tabela = ttk.Frame(janela, padding=10)
        quadro_tabela.pack(fill="both", expand=True)
        self.tabela = ttk.Treeview(
            quadro_tabela, columns=("nome", "preco"), show="headings", height=10
        )
        self.tabela.heading("nome", text="Nome")
        self.tabela.heading("preco", text="Preço")
        self.tabela.column("nome", width=380)
        self.tabela.column("preco", width=110, anchor="e")
        rolagem = ttk.Scrollbar(
            quadro_tabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=rolagem.set)
        self.tabela.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")

        # Cadastro: nome, preco e botao.
        quadro_cadastro = ttk.LabelFrame(janela, text="Cadastrar livro", padding=10)
        quadro_cadastro.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Label(quadro_cadastro, text="Nome:").grid(row=0, column=0, sticky="w")
        self.campo_nome = ttk.Entry(quadro_cadastro, width=42)
        self.campo_nome.grid(row=0, column=1, padx=6, sticky="ew")
        ttk.Label(quadro_cadastro, text="Preço:").grid(row=0, column=2, sticky="w")
        self.campo_preco = ttk.Entry(quadro_cadastro, width=12)
        self.campo_preco.grid(row=0, column=3, padx=6)
        ttk.Button(quadro_cadastro, text="Cadastrar", command=self.cadastrar).grid(
            row=0, column=4
        )
        quadro_cadastro.columnconfigure(1, weight=1)
        # Enter no campo de preco tambem cadastra, como num formulario.
        self.campo_preco.bind("<Return>", lambda evento: self.cadastrar())

        # Ordenacao e exclusao.
        quadro_acoes = ttk.Frame(janela, padding=(10, 0, 10, 10))
        quadro_acoes.pack(fill="x")
        ttk.Label(quadro_acoes, text="Ordenar por:").pack(side="left")
        self.criterio = ttk.Combobox(
            quadro_acoes,
            values=[rotulo for rotulo, codigo in CRITERIOS],
            state="readonly",
            width=22,
        )
        self.criterio.current(0)
        self.criterio.pack(side="left", padx=6)
        ttk.Button(quadro_acoes, text="Ordenar", command=self.ordenar).pack(side="left")
        ttk.Button(
            quadro_acoes, text="Excluir selecionado", command=self.excluir
        ).pack(side="right")

        # Linha de status: deixa visivel que o backend e o C.
        self.status = ttk.Label(
            janela,
            text="Ordenar e excluir rodam no backend em C, via ctypes.",
            padding=(10, 0, 10, 10),
        )
        self.status.pack(fill="x")

        self.atualizar_tabela()

    def atualizar_tabela(self):
        """Redesenha a tabela a partir da lista atual de livros."""
        for item in self.tabela.get_children():
            self.tabela.delete(item)
        for livro in self.livros:
            preco = f"R$ {livro['preco']:.2f}".replace(".", ",")
            self.tabela.insert("", "end", values=(livro["nome"], preco))

    def cadastrar(self):
        """Valida os campos e acrescenta o livro ao catalogo."""
        try:
            livro = validar_livro(self.campo_nome.get(), self.campo_preco.get())
        except ValueError as erro:
            messagebox.showwarning("Cadastro", str(erro), parent=self.janela)
            return
        self.livros.append(livro)
        self.campo_nome.delete(0, "end")
        self.campo_preco.delete(0, "end")
        self.campo_nome.focus_set()
        self.atualizar_tabela()
        self.status.config(text=f"Livro cadastrado: {livro['nome']}.")

    def excluir(self):
        """Exclui a linha selecionada, com confirmacao, chamando o C."""
        selecionado = self.tabela.selection()
        if not selecionado:
            messagebox.showwarning(
                "Excluir", "Selecione um livro na tabela primeiro.", parent=self.janela
            )
            return
        indice = self.tabela.index(selecionado[0])
        nome = self.livros[indice]["nome"]
        if not messagebox.askyesno(
            "Excluir", f"Excluir '{nome}' do catálogo?", parent=self.janela
        ):
            return
        self.livros = self.backend.remover(self.livros, indice)
        self.atualizar_tabela()
        self.status.config(text=f"Livro excluído pelo backend em C: {nome}.")

    def ordenar(self):
        """Ordena pelo criterio escolhido, chamando o C."""
        if not self.livros:
            self.status.config(text="O catálogo está vazio, nada para ordenar.")
            return
        codigo = CRITERIOS[self.criterio.current()][1]
        self.livros = self.backend.ordenar(self.livros, codigo)
        self.atualizar_tabela()
        self.status.config(
            text=f"Catálogo ordenado pelo backend em C: {self.criterio.get()}."
        )


def main():
    """Carrega o backend em C e abre a janela."""
    try:
        backend = BackendC()
    except OSError:
        # Sem a biblioteca compilada nao ha backend: avisa o passo que
        # falta em vez de mostrar o erro cru do ctypes.
        janela = tk.Tk()
        janela.withdraw()
        messagebox.showerror(
            "Catálogo de Livros",
            "Não encontrei a biblioteca do backend em C (catalogo.dll).\n\n"
            "Rode o compilar_dll.bat uma vez, nesta mesma pasta, e abra "
            "a interface de novo.",
        )
        janela.destroy()
        return

    janela = tk.Tk()
    InterfaceCatalogo(janela, backend)
    janela.mainloop()


if __name__ == "__main__":
    main()
