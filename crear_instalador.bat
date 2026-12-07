@echo off
REM ============================================================
REM  LiberaPro - Crea el INSTALADOR (InstaladorLiberaPro.exe)
REM  1) Compila LiberaPro.exe con PyInstaller.
REM  2) Lo envuelve en un instalador con Inno Setup.
REM  Requiere: Python (python.org, con "Add Python to PATH")
REM            Inno Setup (https://jrsoftware.org/isdl.php)
REM ============================================================
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] No se encontro Python. Instalalo desde https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/2] Creando LiberaPro.exe ...
python -m pip install --quiet pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name LiberaPro main.py
if errorlevel 1 (
    echo [ERROR] La creacion del .exe fallo.
    pause
    exit /b 1
)

echo [2/2] Creando el instalador ...
set ISCC=
for %%P in ("%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe") do (
    if exist %%P set ISCC=%%P
)
if "%ISCC%"=="" (
    echo [AVISO] No se encontro Inno Setup: queda solo el .exe en dist\LiberaPro.exe
    echo         Para el instalador, instala Inno Setup desde https://jrsoftware.org/isdl.php
    echo         y vuelve a correr este archivo.
    pause
    exit /b 0
)
%ISCC% instalador.iss
if errorlevel 1 (
    echo [ERROR] Inno Setup fallo al crear el instalador.
    pause
    exit /b 1
)

echo.
echo LISTO: tu instalador esta en  instalador\InstaladorLiberaPro.exe
echo Ese es el archivo que instalas (o compartes): instala LiberaPro
echo en el PC con acceso directo en el escritorio.
pause
