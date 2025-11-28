@echo off
echo Instalando dependencias do Extrator de PDF...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo Ocorreu um erro na instalacao. Verifique se o Python esta instalado e no PATH.
    pause
    exit /b %errorlevel%
)
echo.
echo Dependencias instaladas com sucesso!
echo Voce ja pode rodar o run.py ou clicar nele.
pause
