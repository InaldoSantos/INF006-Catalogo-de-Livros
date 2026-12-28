# Catálogo de Livros (INF006)

Versão própria, construída por etapas, da atividade prática **Ordenação de Catálogo de Livros** da disciplina INF006, Estrutura de Dados e Algoritmos, do curso de ADS do IFBA, semestre 2026.2, professor José Dihego.

A atividade pede ordenar um catálogo de livros por nome ou preço, em ordem crescente ou decrescente, com backend obrigatoriamente em C e interface gráfica livre.

## Origem e créditos

Este projeto é uma versão própria de estudo e portfólio, refeita etapa por etapa para entender cada parte. A versão entregue pela equipe ficou no repositório [Erisson00/Catalogo_de_Livros](https://github.com/Erisson00/Catalogo_de_Livros), com backend em C, interface Tkinter em Python chamando uma DLL por `ctypes`, cadastro, exclusão e ordenação. A nota da atividade foi 8,0.

Aqui, o desenho é outro: um único Insertion Sort atende aos 4 critérios, porque o critério fica isolado em funções de comparação passadas por ponteiro de função.

## O que já funciona

- Struct `Livro` com nome e preço.
- Insertion Sort in loco, com variável chave e deslocamentos.
- Quatro comparadores: nome crescente, nome decrescente, preço crescente e preço decrescente.
- `ordenarCatalogo`, porta de entrada para a interface escolher o critério por um código numérico de 0 a 3.
- `removerLivro`, remoção por índice com deslocamento dos elementos seguintes, sem deixar buraco no vetor.
- Demonstração no terminal com as 4 ordenações e uma remoção.
- Interface gráfica Tkinter em `interface.py`, com tabela, cadastro com validação, exclusão do selecionado com confirmação e ordenação nos 4 critérios, chamando o backend em C por `ctypes`. A janela abre com 5 livros de exemplo e o catálogo vive em memória.

## Conceitos da disciplina aplicados

- Struct como modelagem de dados.
- Vetor passado para função como endereço do primeiro elemento, com tamanho separado.
- Insertion Sort e seu custo: melhor caso O(n) com catálogo já ordenado, pior caso O(n²) com catálogo invertido.
- Ponteiro para função de comparação.
- Estabilidade: livros com preços iguais mantêm a ordem original.
- Remoção em vetor sequencial com deslocamento e validação de índice.
- Enum para nomear os códigos de critério que a interface vai mandar.

## Como abrir a interface gráfica

No Windows, compile a biblioteca do backend em C uma vez, pelo script, e depois abra a interface:

```powershell
.\compilar_dll.bat
python interface.py
```

O script confere se o GCC existe, compila a `catalogo.dll` a partir do `catalogo.c` e avisa o próximo passo. A DLL não fica no repositório: ela é compilada na máquina de quem roda. Se a interface abrir sem a DLL, ela avisa para rodar o script antes.

No Linux, o equivalente é compilar o `catalogo.so` e abrir a mesma interface:

```sh
gcc -Wall -Wextra -std=c11 -fPIC -shared -DCATALOGO_SEM_MAIN catalogo.c -o catalogo.so
python3 interface.py
```

## Como compilar e executar a demonstração

Com o GCC instalado:

```sh
gcc -Wall -Wextra -std=c11 catalogo.c -o catalogo
./catalogo
```

No Windows, o executável gerado é `catalogo.exe`:

```powershell
gcc -Wall -Wextra -std=c11 catalogo.c -o catalogo.exe
.\catalogo.exe
```

## Etapas

- Etapa 0, origem, créditos e decisões: em andamento, faltam os nomes dos integrantes da equipe para os créditos completos.
- Etapa 1, núcleo de ordenação em C: aprovada em 23/12/2026.
- Etapa 2, operações do catálogo em C: aprovada em 23/12/2026.
- Etapa 3, integração e interface gráfica: aprovada em 28/12/2026. Interface Tkinter em Python chamando o C por `ctypes`, com cadastro, exclusão e ordenação, e script para compilar a DLL no Windows sem versionar binário.
- Etapa 4, testes, README final e publicação completa.

## Testes já feitos

Compilação sem avisos com `gcc -Wall -Wextra -std=c11` e casos conferidos com asserções: os 4 critérios de ordenação, preços iguais mantendo a ordem original, catálogo já ordenado, catálogo invertido, um único livro, catálogo vazio, critério inválido sem mexer na ordem, remoção no início, no meio e no fim, índices inválidos e o fluxo ordenar, excluir e ordenar de novo.

Na Etapa 3, a biblioteca compartilhada compilada do `catalogo.c` foi chamada pelo `ctypes` a partir do `interface.py`, conferindo os 4 critérios, critério inválido, remoção no início, no meio e no fim e o fluxo ordenar, excluir e ordenar de novo, além da validação do cadastro com nome vazio, nome longo demais contando bytes em UTF-8, preço com vírgula, preço zero e preço com letra.
