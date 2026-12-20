@echo off
cd /d "%~dp0..\.."
if not exist ".venv311\Scripts\python.exe" (
    if exist "%LocalAppData%\Programs\Python\Python311\python.exe" (
        "%LocalAppData%\Programs\Python\Python311\python.exe" -m venv .venv311 || exit /b 1
    ) else (
        py -3.11 -m venv .venv311 || exit /b 1
    )
)
".venv311\Scripts\python.exe" -m pip install --no-deps torch==2.6.0+cu124 --index-url https://download.pytorch.org/whl/cu124 || (pause & exit /b 1)
".venv311\Scripts\python.exe" -m pip install --find-links notebooks\setup -r notebooks\setup\requirements-lock.txt || (pause & exit /b 1)
".venv311\Scripts\python.exe" -m pip check || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run sources || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run weight_fetch || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run external_normalization || (pause & exit /b 1)
if not "%~1"=="--quiet" pause
