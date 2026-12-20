@echo off
cd /d "%~dp0..\.."
".venv311\Scripts\python.exe" app.py --run reproduce --force-retrain || (pause & exit /b 1)
pause
