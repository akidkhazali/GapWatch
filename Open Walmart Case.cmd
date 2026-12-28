@echo off
cd /d "%~dp0"
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B src\b4_case.py %*
if errorlevel 1 pause
