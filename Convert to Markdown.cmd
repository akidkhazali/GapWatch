@echo off
cd /d "%~dp0"
"%LOCALAPPDATA%\GapMD\Scripts\python.exe" gap_md.py %*
if errorlevel 1 pause
