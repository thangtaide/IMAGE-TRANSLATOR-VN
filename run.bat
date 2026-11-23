@echo off
setlocal
cd /d "%~dp0"
set APP=dist\ImageTranslatorVN\ImageTranslatorVN.exe
if exist "%APP%" (
    start "" "%APP%"
    exit /b 0
)
if not exist .venv\Scripts\pythonw.exe (
    echo Run install.bat first.
    pause
    exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" "main.py"
