@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" studio.py --open
) else (
    python studio.py --open
)
pause
