"""Testes automatizados do Catalogo de Livros da INF006.

Etapa 4: confere a integracao inteira pelo mesmo caminho que a janela
usa, importando BackendC e validar_livro do interface.py. Ordenar e
remover rodam de verdade no backend em C, via ctypes.

Como rodar, depois de compilar a biblioteca:
    Windows:  .\\compilar_dll.bat   e depois   python testes.py
    Linux:    gcc -Wall -Wextra -std=c11 -fPIC -shared -DCATALOGO_SEM_MAIN catalogo.c -o catalogo.so
              python3 testes.py
"""

import os
import sys

from interface import LIVROS_EXEMPLO, BackendC, validar_livro

# Contador de casos que passaram, para o resumo no fim.
CASOS = 0


def conferir(descricao, condicao):
    """Registra um caso: passa em silencio, falha dizendo qual foi."""
    global CASOS
    if not condicao:
        raise AssertionError(f"Falhou: {descricao}")
    CASOS += 1


def nomes(livros):
    """Extrai so os nomes, para comparar a ordem do catalogo."""
    return [livro["nome"] for livro in livros]


def testar_ordenacao(backend):
    """Os 4 criterios, estabilidade e casos de borda do tamanho."""
    livros = [dict(livro) for livro in LIVROS_EXEMPLO]
    esperado = {
        0: ["A Hora da Estrela", "Capitães da Areia", "Dom Casmurro",
            "Grande Sertão: Veredas", "Memórias Póstumas de Brás Cubas"],
        1: ["Memórias Póstumas de Brás Cubas", "Grande Sertão: Veredas",
            "Dom Casmurro", "Capitães da Areia", "A Hora da Estrela"],
        2: ["A Hora da Estrela", "Capitães da Areia", "Dom Casmurro",
            "Memórias Póstumas de Brás Cubas", "Grande Sertão: Veredas"],
        3: ["Grande Sertão: Veredas", "Memórias Póstumas de Brás Cubas",
            "Dom Casmurro", "Capitães da Areia", "A Hora da Estrela"],
    }
    for criterio, ordem in esperado.items():
        resultado = backend.ordenar(livros, criterio)
        conferir(f"criterio {criterio} ordena certo", nomes(resultado) == ordem)
        # Acentos e precos atravessam o ctypes sem se perder.
        precos = {livro["nome"]: livro["preco"] for livro in livros}
        conferir(
            f"criterio {criterio} preserva os precos",
            all(abs(livro["preco"] - precos[livro["nome"]]) < 0.001
                for livro in resultado),
        )

    # Precos iguais mantem a ordem original nos dois sentidos:
    # e a estabilidade do Insertion Sort.
    empatados = [
        {"nome": "Primeiro", "preco": 20.0},
        {"nome": "Segundo", "preco": 10.0},
        {"nome": "Terceiro", "preco": 20.0},
    ]
    conferir(
        "precos iguais estaveis no crescente",
        nomes(backend.ordenar(empatados, 2)) == ["Segundo", "Primeiro", "Terceiro"],
    )
    conferir(
        "precos iguais estaveis no decrescente",
        nomes(backend.ordenar(empatados, 3)) == ["Primeiro", "Terceiro", "Segundo"],
    )

    # Bordas: ja ordenado, invertido, um livro e vazio.
    ordenado = backend.ordenar(livros, 0)
    conferir("ja ordenado nao muda",
             nomes(backend.ordenar(ordenado, 0)) == nomes(ordenado))
    invertido = list(reversed(ordenado))
    conferir("invertido volta ao certo",
             nomes(backend.ordenar(invertido, 0)) == nomes(ordenado))
    conferir("um livro so",
             nomes(backend.ordenar([livros[0]], 2)) == [livros[0]["nome"]])
    conferir("catalogo vazio", backend.ordenar([], 0) == [])

    # Criterio que nao existe e rejeitado, sem mexer na ordem.
    try:
        backend.ordenar(livros, 99)
        conferir("criterio invalido rejeitado", False)
    except ValueError:
        conferir("criterio invalido rejeitado", True)


def testar_remocao(backend):
    """Remocao no inicio, no meio e no fim, e o fluxo completo."""
    livros = [dict(livro) for livro in LIVROS_EXEMPLO]
    conferir("remover o primeiro",
             nomes(backend.remover(livros, 0)) == nomes(livros[1:]))
    conferir("remover o do meio",
             nomes(backend.remover(livros, 2))
             == [livros[i]["nome"] for i in (0, 1, 3, 4)])
    conferir("remover o ultimo",
             nomes(backend.remover(livros, 4)) == nomes(livros[:4]))
    conferir("remover o unico livro", backend.remover([livros[0]], 0) == [])

    # O fluxo da janela: ordenar, excluir o primeiro e ordenar de novo.
    fluxo = backend.ordenar(backend.remover(backend.ordenar(livros, 2), 0), 0)
    conferir(
        "fluxo ordenar, excluir e ordenar",
        nomes(fluxo) == ["Capitães da Areia", "Dom Casmurro",
                          "Grande Sertão: Veredas",
                          "Memórias Póstumas de Brás Cubas"],
    )


def testar_validacao():
    """Cadastro: o que entra e o que a validacao barra."""
    conferir("preco com virgula aceito",
             validar_livro("  Novo Livro ", "39,90")
             == {"nome": "Novo Livro", "preco": 39.90})
    invalidos = [
        ("", "10"),        # nome vazio
        ("á" * 60, "10"),  # nome longo demais contando bytes em UTF-8
        ("Livro", "0"),    # preco zero
        ("Livro", "abc"),  # preco com letra
        ("Livro", "inf"),  # preco infinito
    ]
    for nome, preco in invalidos:
        try:
            validar_livro(nome, preco)
            conferir(f"cadastro invalido rejeitado: {nome!r}, {preco!r}", False)
        except ValueError:
            conferir(f"cadastro invalido rejeitado: {nome!r}, {preco!r}", True)


def main():
    """Carrega o backend em C e roda todos os grupos de casos."""
    try:
        backend = BackendC()
    except OSError:
        # Sem a biblioteca compilada nao ha o que testar: diz o comando.
        if os.name == "nt":
            comando = ".\\compilar_dll.bat"
        else:
            comando = ("gcc -Wall -Wextra -std=c11 -fPIC -shared "
                       "-DCATALOGO_SEM_MAIN catalogo.c -o catalogo.so")
        print("Nao encontrei a biblioteca do backend em C.")
        print(f"Compile antes com: {comando}")
        return 1

    testar_ordenacao(backend)
    testar_remocao(backend)
    testar_validacao()
    print(f"Todos os {CASOS} casos passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
