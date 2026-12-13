@echo off
cd /d "%~dp0"
if not exist ".venv-desktop\Scripts\pythonw.exe" (echo Masaustu ortami bulunamadi. DESKTOP_README.md dosyasini izleyin. & exit /b 2)
start "" ".venv-desktop\Scripts\pythonw.exe" -B run_desktop.py
