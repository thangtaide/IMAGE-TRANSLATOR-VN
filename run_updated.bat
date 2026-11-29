@echo off
setlocal
cd /d "%~dp0"
set APP=dist\ImageTranslatorVN\ImageTranslatorVN.exe
if not exist "%APP%" goto missing
start "" "%APP%"
exit /b 0
:missing
echo Updated executable not found. Read docs\reports\BUILD_REPORT.md or run run_source.bat.
pause
exit /b 1
