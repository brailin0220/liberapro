@echo off
REM ============================================================
REM  LiberaPro - Crea el LiberaPro.exe (doble clic y espera)
REM  Requiere Python instalado en Windows (python.org) con la
REM  opcion "Add Python to PATH" marcada al instalar.
REM ============================================================
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] No se encontro Python. Instalalo desde https://www.python.org/downloads/
    echo         y marca la casilla "Add Python to PATH" durante la instalacion.
    pause
    exit /b 1
)

echo Instalando PyInstaller (solo la primera vez)...
python -m pip install --quiet pyinstaller
if errorlevel 1 (
    echo [ERROR] No se pudo instalar PyInstaller. Revisa tu conexion a internet.
    pause
    exit /b 1
)

echo Creando LiberaPro.exe ...
python -m PyInstaller --noconfirm --onefile --windowed --name LiberaPro main.py
if errorlevel 1 (
    echo [ERROR] La creacion del .exe fallo.
    pause
    exit /b 1
)

echo.
echo LISTO: tu programa esta en la carpeta  dist\LiberaPro.exe
echo Puedes copiar ese archivo a donde quieras (el escritorio, por ejemplo).
echo La base de datos (liberapro.db) se crea junto al .exe cuando lo abras.
pause
