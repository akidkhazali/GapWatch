@echo off
setlocal
cd /d "%~dp0src"
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 (
    echo GapWatch needs Python 3.11 or newer with the Windows py launcher.
    echo Download Python from https://www.python.org/downloads/windows/
    pause
    exit /b 1
)
if not defined SEC_USER_AGENT (
    set /p "GAPWATCH_EMAIL=Contact email for SEC requests: "
    if not defined GAPWATCH_EMAIL exit /b 1
)
py -3 -B -m gapwatch_web --open
if errorlevel 1 pause
