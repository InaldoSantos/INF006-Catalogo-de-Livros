# Catálogo de Livros (INF006)

Versão própria, construída por etapas, da atividade prática **Ordenação de Catálogo de Livros** da disciplina INF006, Estrutura de Dados e Algoritmos, do curso de ADS do IFBA, semestre 2026.2, professor José Dihego.

A atividade pede ordenar um catálogo de livros por nome ou preço, em ordem crescente ou decrescente, com backend obrigatoriamente em C e interface gráfica livre. A nota da versão entregue pela equipe foi 8,0.

Aqui, o desenho é outro: um único Insertion Sort atende aos 4 critérios, porque o critério fica isolado em funções de comparação passadas por ponteiro de função. A janela Tkinter em Python cadastra, exclui e ordena chamando o backend em C por `ctypes`, então o algoritmo e a remoção rodam de verdade em C, e não numa reescrita em Python.

![Interface do Catálogo de Livros ordenada por nome crescente](docs/interface.png)

## Estrutura do projeto

| Arquivo | Papel |
|---|---|
| `catalogo.c` | Backend em C: struct `Livro`, comparadores, Insertion Sort, `ordenarCatalogo` por código de critério e `removerLivro` por índice. Também compila como demonstração no terminal. |
| `interface.py` | Janela Tkinter com tabela, cadastro com validação, exclusão do selecionado com confirmação e ordenação nos 4 critérios, chamando o C por `ctypes`. Abre com 5 livros de exemplo. |
| `compilar_dll.bat` | Script do Windows que compila a `catalogo.dll` a partir do `catalogo.c`, conferindo o GCC antes. |
| `testes.py` | Testes automatizados da integração, pelo mesmo caminho que a janela usa. |
| `.gitignore` | Binários gerados na compilação fora do repositório: a biblioteca é compilada na máquina de quem roda. |
| `docs/interface.png` | Captura da janela rodando no Windows, com o catálogo ordenado pelo backend em C. |

## Como abrir a interface gráfica

No Windows, compile a biblioteca do backend em C uma vez, pelo script, e depois abra a interface:

```powershell
.\compilar_dll.bat
python interface.py
```

O script confere se o GCC existe, compila a `catalogo.dll` a partir do `catalogo.c` e avisa o próximo passo. A DLL não fica no repositório. Se a interface abrir sem a DLL, ela avisa para rodar o script antes.

No Linux, o equivalente é compilar o `catalogo.so` e abrir a mesma interface:

```sh
gcc -Wall -Wextra -std=c11 -fPIC -shared -DCATALOGO_SEM_MAIN catalogo.c -o catalogo.so
python3 interface.py
```

## Como rodar os testes

Depois de compilar a biblioteca, como acima:

```powershell
python testes.py
```

No Linux, `python3 testes.py`. Os testes importam `BackendC` e `validar_livro` do `interface.py` e conferem, com asserções: os 4 critérios de ordenação com acentos e preços preservados, preços iguais mantendo a ordem original nos dois sentidos, catálogo já ordenado, invertido, com um livro e vazio, critério inválido rejeitado, remoção no início, no meio e no fim, o fluxo ordenar, excluir e ordenar de novo e a validação do cadastro, com preço com vírgula aceito e nome vazio, nome longo demais contando bytes em UTF-8, preço zero, com letra e infinito rejeitados. Sem a biblioteca compilada, o `testes.py` avisa o comando certo em vez de quebrar.

## Como compilar e executar a demonstração

O mesmo `catalogo.c` compila como programa de terminal, mostrando as 4 ordenações e uma remoção, sem interface:

```sh
gcc -Wall -Wextra -std=c11 catalogo.c -o catalogo
./catalogo
```

No Windows, o executável gerado é `catalogo.exe`:

```powershell
gcc -Wall -Wextra -std=c11 catalogo.c -o catalogo.exe
.\catalogo.exe
```

## Conceitos da disciplina aplicados

- Struct como modelagem de dados e como contrato entre C e Python, com o mesmo desenho dos dois lados da chamada.
- Vetor passado para função como endereço do primeiro elemento, com tamanho separado, agora atravessando a fronteira entre as duas linguagens.
- Insertion Sort in loco, com variável chave e deslocamentos, e seu custo: melhor caso O(n) com catálogo já ordenado, pior caso O(n²) com catálogo invertido.
- Ponteiro para função de comparação: um único algoritmo, 4 critérios.
- Estabilidade: livros com preços iguais mantêm a ordem original.
- Remoção em vetor sequencial com deslocamento e validação de índice.
- Enum para nomear os códigos de critério que a interface manda pelo `ctypes`.
- Biblioteca compartilhada compilada do código-fonte e chamada pela interface, sem binário versionado.
- Validação de entrada na borda do programa, antes de o dado chegar à struct de tamanho fixo.

## Limites conhecidos

- O catálogo vive só em memória: fechar a janela apaga os cadastros. Persistência em arquivo é evolução possível, fora do escopo da atividade.
- O preço é `float`, como na struct da atividade. Para dinheiro de verdade, o desenho certo seria centavos inteiros.
- A ordenação por nome segue `strcmp`, byte a byte, sem regra alfabética completa para maiúsculas e acentos.
- O nome cabe em 100 caracteres na struct, e a validação conta bytes em UTF-8 para acento não estourar o limite.

## Origem e créditos

Este projeto é uma versão própria de estudo e portfólio, refeita etapa por etapa para entender cada parte, sem fork da versão entregue. A versão da equipe ficou no repositório [Erisson00/Catalogo_de_Livros](https://github.com/Erisson00/Catalogo_de_Livros), com backend em C, interface Tkinter em Python chamando uma DLL por `ctypes`, cadastro, exclusão e ordenação.

A equipe da versão entregue foi Rosinaldo dos Santos, Jamile Oliveira, Erisson Conceição e Vitor Augusto Seixas. Naquela versão, Rosinaldo participou de tudo um pouco: backend, interface, testes e apresentação.

## Etapas

- Etapa 0, origem, créditos e decisões: aprovada. Caminho, ritmo, escopo e integração decididos em 23/12/2026 e créditos completos da equipe registrados em 28/12/2026.
- Etapa 1, núcleo de ordenação em C: aprovada em 23/12/2026.
- Etapa 2, operações do catálogo em C: aprovada em 23/12/2026.
- Etapa 3, integração e interface gráfica: aprovada em 28/12/2026. Interface Tkinter em Python chamando o C por `ctypes`, com cadastro, exclusão e ordenação, e script para compilar a DLL no Windows sem versionar binário.
- Etapa 4, testes, README final e publicação: aprovada em 28/12/2026. Testes automatizados versionados, README final com estrutura e limites e licença MIT.

## Licença

MIT. Veja o arquivo `LICENSE`.
