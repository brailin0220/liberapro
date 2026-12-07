@echo off
REM LiberaPro sin compilar: abre la herramienta usando Python directamente.
cd /d "%~dp0"
python main.py
if errorlevel 1 (
    echo.
    echo [ERROR] No se pudo abrir. Verifica que Python este instalado
    echo         con la opcion "Add Python to PATH" marcada.
    pause
)
