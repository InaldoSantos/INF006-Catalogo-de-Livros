@echo off
rem Compila a catalogo.dll, a biblioteca do backend em C que a
rem interface.py chama via ctypes. Rode uma vez antes de abrir a
rem interface, e de novo sempre que o catalogo.c mudar.
rem A DLL gerada nao vai para o GitHub: ela e compilada na maquina
rem de quem roda, a partir do codigo-fonte.

cd /d "%~dp0"

rem Confere o compilador antes, para o erro ser claro se ele faltar.
where gcc >nul 2>nul
if errorlevel 1 (
    echo Nao encontrei o gcc nesta maquina.
    echo Instale o GCC ^(por exemplo, pelo MSYS2 ou pelo winget^) e rode este script de novo.
    pause
    exit /b 1
)

rem -shared gera a biblioteca, CATALOGO_SEM_MAIN tira o main de
rem demonstracao da biblioteca e export-all-symbols expoe as funcoes
rem ordenarCatalogo e removerLivro para o ctypes enxergar.
gcc -Wall -Wextra -std=c11 -shared -DCATALOGO_SEM_MAIN catalogo.c -o catalogo.dll -Wl,--export-all-symbols
if errorlevel 1 (
    echo A compilacao falhou. Veja o erro acima.
    pause
    exit /b 1
)

echo catalogo.dll compilada com sucesso.
echo Agora abra a interface com: python interface.py
pause
