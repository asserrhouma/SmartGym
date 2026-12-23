@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Environnement absent. Consulter README.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" app.py --interface
if errorlevel 1 pause

