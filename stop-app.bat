@echo off
REM Script para detener la aplicación Flask
REM Uso: stop-app.bat

echo.
echo  Deteniendo Storage Server...
echo.

REM Intentar detener procesos de Python que estén usando main.py
echo  Buscando procesos de la aplicación...

REM Matar procesos de Python que contengan main.py en su línea de comandos
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo csv ^| findstr /i "main.py"') do (
    echo  Deteniendo proceso Python PID: %%i
    taskkill /f /pid %%i >nul 2>&1
)

REM También intentar detener cualquier proceso usando el puerto 5000
echo  Verificando puerto 5000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do (
    if not "%%a"=="0" (
        echo  Deteniendo proceso en puerto 5000 PID: %%a
        taskkill /f /pid %%a >nul 2>&1
    )
)

REM Método alternativo: matar todos los procesos de Python del entorno virtual
echo  Verificando procesos del entorno virtual...
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo csv ^| findstr /i "venv"') do (
    echo  Deteniendo proceso del entorno virtual PID: %%i
    taskkill /f /pid %%i >nul 2>&1
)

echo.
echo  Storage Server detenido.
echo  Proceso de detención completado.
echo.
pause