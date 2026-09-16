@echo off
cd /d "%~dp0"
set PYTHONPATH=%~dp0
set PYTHONNOUSERSITE=1
if exist ".venv\Scripts\pythonw.exe" (
  start "" ".venv\Scripts\pythonw.exe" apostas_web.py
  exit /b 0
)
if exist ".venv\Scripts\python.exe" (
  start "" ".venv\Scripts\python.exe" apostas_web.py
  exit /b 0
)
echo Erro: ambiente .venv nao encontrado. Rode install.bat nesta pasta.
pause
exit /b 1
