@echo off
REM Script para iniciar la aplicación Flask
REM Uso: start-app.bat

echo.
echo  Iniciando Storage Server...
echo  Directorio actual: %CD%
echo.

REM Verificar si existe el entorno virtual
if not exist "venv\Scripts\python.exe" (
    echo  Error: No se encontró el entorno virtual en 'venv'
    echo    Asegurate de que el entorno virtual esté creado.
    pause
    exit /b 1
)

REM Verificar si main.py existe
if not exist "main.py" (
    echo  Error: No se encontró main.py
    pause
    exit /b 1
)

echo  Activando entorno virtual...
echo  Iniciando servidor Flask...
echo  La aplicación estará disponible en: http://127.0.0.1:5000
echo  Para detener el servidor, usa Ctrl+C o ejecuta stop-app.bat
echo ─────────────────────────────────────────────────────
echo.

REM Ejecutar la aplicación usando el Python del entorno virtual
venv\Scripts\python.exe main.py