@echo off
cd /d "%~dp0..\.."
".venv311\Scripts\python.exe" app.py --run evaluate_team || (pause & exit /b 1)
pause
