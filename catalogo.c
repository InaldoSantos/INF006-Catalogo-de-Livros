#include <stdio.h>
#include <string.h>

/*
 * Catalogo de Livros - versao propria por etapas
 *
 * Etapa 1 aprovada em 23/12/2026: nucleo de ordenacao em C.
 * Etapa 2 aprovada em 23/12/2026: operacoes do catalogo para a
 * interface chamar via ctypes, mantendo cadastro e exclusao no escopo.
 * Etapa 3: o mesmo arquivo compila como biblioteca da interface
 * Tkinter, com CATALOGO_SEM_MAIN tirando o main de demonstracao.
 *
 * Conceitos das aulas aplicados aqui:
 * - struct para modelar um livro (Jose Dihego, Aula 004)
 * - vetor de structs + tamanho passado separadamente (Aula 003)
 * - Insertion Sort in loco, com variavel chave e deslocamentos
 *   (Jose Dihego, Aula 003; Allan Edgard, Aula 004)
 * - ponteiro para funcao: um unico algoritmo, varios criterios
 *   de comparacao (Jose Dihego, Aula 003)
 * - remocao em vetor com deslocamento dos elementos seguintes,
 *   sem deixar buraco no meio do catalogo
 */

typedef struct {
    char nome[100];
    float preco;
} Livro;

/*
 * Um comparador responde: "a deve vir antes ou depois de b?"
 *   retorno < 0  -> a vem antes de b
 *   retorno = 0  -> a e b sao equivalentes no criterio
 *   retorno > 0  -> a vem depois de b
 */
typedef int (*Comparador)(const Livro *a, const Livro *b);

/* Comparador de nome crescente: strcmp ja devolve negativo, zero ou positivo. */
int compararNomeCrescente(const Livro *a, const Livro *b) {
    return strcmp(a->nome, b->nome);
}

/* Comparador de nome decrescente: inverter a e b inverte a ordem. */
int compararNomeDecrescente(const Livro *a, const Livro *b) {
    return strcmp(b->nome, a->nome);
}

/* Comparador de preco crescente, com retorno -1, 0 ou 1. */
int compararPrecoCrescente(const Livro *a, const Livro *b) {
    if (a->preco < b->preco) return -1;
    if (a->preco > b->preco) return 1;
    return 0;
}

/* Comparador de preco decrescente, com retorno -1, 0 ou 1. */
int compararPrecoDecrescente(const Livro *a, const Livro *b) {
    if (a->preco > b->preco) return -1;
    if (a->preco < b->preco) return 1;
    return 0;
}

/*
 * Insertion Sort: a parte esquerda do vetor ja esta ordenada.
 * Pegamos o proximo livro (a chave) e deslocamos para a direita
 * todos os livros que devem vir depois dela, abrindo o espaco
 * onde ela entra.
 */
void insertionSort(Livro livros[], int n, Comparador comparar) {
    for (int i = 1; i < n; i++) {
        Livro chave = livros[i];
        int j = i - 1;

        /* comparar(...) > 0 significa: livros[j] vem depois da chave */
        while (j >= 0 && comparar(&livros[j], &chave) > 0) {
            livros[j + 1] = livros[j];
            j--;
        }
        livros[j + 1] = chave;
    }
}

/*
 * Codigos de criterio que a interface em Python vai mandar pelo ctypes.
 * O Python nao precisa conhecer ponteiro de funcao: ele manda um numero
 * e o C escolhe o comparador certo aqui dentro.
 */
typedef enum {
    ORDENAR_NOME_CRESCENTE = 0,
    ORDENAR_NOME_DECRESCENTE = 1,
    ORDENAR_PRECO_CRESCENTE = 2,
    ORDENAR_PRECO_DECRESCENTE = 3
} CriterioOrdenacao;

/*
 * Porta de entrada da ordenacao para a interface.
 * Retorna 1 quando o criterio e valido e o catalogo foi ordenado.
 * Retorna 0 quando o criterio nao existe, sem mexer no catalogo.
 */
int ordenarCatalogo(Livro livros[], int n, int criterio) {
    Comparador comparar;

    /* Traduz o codigo numerico para o comparador da Etapa 1. */
    switch (criterio) {
        case ORDENAR_NOME_CRESCENTE:
            comparar = compararNomeCrescente;
            break;
        case ORDENAR_NOME_DECRESCENTE:
            comparar = compararNomeDecrescente;
            break;
        case ORDENAR_PRECO_CRESCENTE:
            comparar = compararPrecoCrescente;
            break;
        case ORDENAR_PRECO_DECRESCENTE:
            comparar = compararPrecoDecrescente;
            break;
        default:
            return 0;
    }

    insertionSort(livros, n, comparar);
    return 1;
}

/*
 * Remove o livro da posicao indice deslocando os seguintes para a esquerda,
 * para nao ficar buraco no meio do vetor.
 * Retorna o novo tamanho do catalogo. Indice invalido nao remove nada
 * e devolve o tamanho atual, entao quem chama percebe pelo retorno
 * se a remocao aconteceu: novo tamanho menor que n.
 */
int removerLivro(Livro livros[], int n, int indice) {
    if (n <= 0) {
        return 0;
    }
    if (indice < 0 || indice >= n) {
        return n;
    }

    /* Cada livro seguinte ocupa o lugar do anterior, ate fechar o buraco. */
    for (int i = indice; i < n - 1; i++) {
        livros[i] = livros[i + 1];
    }
    return n - 1;
}

/* Imprime o catalogo no terminal, so para a demonstracao do main. */
void imprimirCatalogo(const char *titulo, const Livro livros[], int n) {
    printf("\n%s\n", titulo);
    for (int i = 0; i < n; i++) {
        printf("  %-40s R$ %6.2f\n", livros[i].nome, livros[i].preco);
    }
}

/*
 * Demonstracao no terminal das Etapas 1 e 2. Na Etapa 3, a biblioteca
 * da interface compila com CATALOGO_SEM_MAIN e este main fica de fora,
 * porque biblioteca nao tem ponto de entrada de programa.
 */
#ifndef CATALOGO_SEM_MAIN
int main(void) {
    Livro catalogo[] = {
        {"Dom Casmurro", 39.90f},
        {"A Hora da Estrela", 29.90f},
        {"Grande Sertao: Veredas", 59.90f},
        {"Capitaes da Areia", 34.90f},
        {"Memorias Postumas de Bras Cubas", 44.90f}
    };
    int n = (int)(sizeof(catalogo) / sizeof(catalogo[0]));

    Livro teste[5];

    memcpy(teste, catalogo, sizeof(catalogo));
    insertionSort(teste, n, compararNomeCrescente);
    imprimirCatalogo("Nome - crescente:", teste, n);

    memcpy(teste, catalogo, sizeof(catalogo));
    insertionSort(teste, n, compararNomeDecrescente);
    imprimirCatalogo("Nome - decrescente:", teste, n);

    memcpy(teste, catalogo, sizeof(catalogo));
    insertionSort(teste, n, compararPrecoCrescente);
    imprimirCatalogo("Preco - crescente:", teste, n);

    memcpy(teste, catalogo, sizeof(catalogo));
    insertionSort(teste, n, compararPrecoDecrescente);
    imprimirCatalogo("Preco - decrescente:", teste, n);

    /* Etapa 2: a interface vai chamar ordenarCatalogo e removerLivro. */
    memcpy(teste, catalogo, sizeof(catalogo));
    ordenarCatalogo(teste, n, ORDENAR_PRECO_CRESCENTE);
    int novoTamanho = removerLivro(teste, n, 0);
    imprimirCatalogo("Preco crescente, removendo o primeiro:", teste, novoTamanho);

    return 0;
}
#endif /* CATALOGO_SEM_MAIN */
