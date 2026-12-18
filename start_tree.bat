@echo off

REM Point this directory where the script lives.
cd /d "C:\Users\Administrator\Downloads\file indexer\index v.5"
:loop

REM Point this where the shared directories are.
python serve_tree.py "G:\FILES" 8080
timeout /t 5 /nobreak >nul
goto loop