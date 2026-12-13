@echo off
cd /d "%~dp0"
if not exist ".venv-phase7a\Scripts\python.exe" (echo Ortam bulunamadi. README.md kurulum adimlarini izleyin. & exit /b 2)
".venv-phase7a\Scripts\python.exe" -B run.py app
