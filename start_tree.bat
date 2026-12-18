@echo off

REM Point this directory where the script lives.
cd /d "C:\path\to\script"
:loop

REM Point this where the shared directories are.
python serve_tree.py "C:\path\to\shared" 8080
timeout /t 5 /nobreak >nul
goto loop
