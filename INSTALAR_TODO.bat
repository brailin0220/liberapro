@echo off
REM ============================================================
REM  LiberaPro - TODO EN UNO (Windows 11)
REM  Doble clic y este archivo hace todo:
REM    1) Instala Python e Inno Setup con winget (si faltan).
REM    2) Fabrica LiberaPro.exe (PyInstaller).
REM    3) Crea el InstaladorLiberaPro.exe (Inno Setup) y lo abre.
REM ============================================================
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title LiberaPro - Preparando tu instalador

echo.
echo  ==================================================
echo   LIBERAPRO - Preparando todo por ti, espera...
echo  ==================================================
echo.

REM ---------- 1) Python ----------
set "PYEXE="
for %%P in ("%LocalAppData%\Programs\Python\Python313\python.exe"
            "%LocalAppData%\Programs\Python\Python312\python.exe"
            "%LocalAppData%\Programs\Python\Python311\python.exe"
            "%ProgramFiles%\Python313\python.exe"
            "%ProgramFiles%\Python312\python.exe"
            "%ProgramFiles%\Python311\python.exe") do (
    if exist %%P set "PYEXE=%%~P"
)
if not defined PYEXE (
    where python >nul 2>&1 && set "PYEXE=python"
)
if not defined PYEXE (
    echo [1/4] Instalando Python (esto puede tardar unos minutos)...
    winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
    if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PYEXE=%LocalAppData%\Programs\Python\Python312\python.exe"
)
if not defined PYEXE (
    echo.
    echo [ERROR] No se encontro Python despues de instalar.
    echo         Instalalo a mano desde https://www.python.org/downloads/
    echo         marcando "Add Python to PATH" y vuelve a correr este archivo.
    pause
    exit /b 1
)
echo [OK] Python: %PYEXE%

REM ---------- 2) Inno Setup ----------
set "ISCC="
for %%P in ("%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
            "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
            "%ProgramFiles%\Inno Setup 6\ISCC.exe") do (
    if exist %%P set "ISCC=%%~P"
)
if not defined ISCC (
    echo [2/4] Instalando Inno Setup...
    winget install -e --id JRSoftware.InnoSetup --accept-source-agreements --accept-package-agreements
    for %%P in ("%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
                "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
                "%ProgramFiles%\Inno Setup 6\ISCC.exe") do (
        if exist %%P set "ISCC=%%~P"
    )
)
if defined ISCC (echo [OK] Inno Setup: %ISCC%) else (echo [AVISO] Sin Inno Setup: se creara solo el .exe, sin instalador.)

REM ---------- 3) Fabricar LiberaPro.exe ----------
echo [3/4] Fabricando LiberaPro.exe ...
"%PYEXE%" -m pip install --quiet pyinstaller
if errorlevel 1 (
    echo [ERROR] No se pudo instalar PyInstaller. Revisa tu internet.
    pause
    exit /b 1
)
"%PYEXE%" -m PyInstaller --noconfirm --onefile --windowed --name LiberaPro main.py
if errorlevel 1 (
    echo [ERROR] La fabricacion del .exe fallo. Mandale una foto de esta ventana a Goku.
    pause
    exit /b 1
)

REM ---------- 4) Crear el instalador ----------
if defined ISCC (
    echo [4/4] Creando tu instalador...
    "%ISCC%" instalador.iss
    if errorlevel 1 (
        echo [ERROR] Inno Setup fallo. Mandale una foto de esta ventana a Goku.
        pause
        exit /b 1
    )
    echo.
    echo  ==================================================
    echo   LISTO, BRAILIN: tu instalador es
    echo   instalador\InstaladorLiberaPro.exe
    echo   Lo abro ahora para que instales LiberaPro.
    echo  ==================================================
    echo.
    start "" "instalador\InstaladorLiberaPro.exe"
) else (
    echo.
    echo  LISTO: tu programa esta en dist\LiberaPro.exe
    echo  (Sin instalador porque Inno Setup no se instalo; ese exe ya abre la herramienta.)
    start "" "dist\LiberaPro.exe"
)
pause
endlocal
