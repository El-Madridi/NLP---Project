@echo off
setlocal
cd /d "%~dp0..\.."
set CPU=0
set QUIET=0
for %%A in (%*) do (
    if /I "%%~A"=="--cpu" set CPU=1
    if /I "%%~A"=="--quiet" set QUIET=1
)
if not exist ".venv311\Scripts\python.exe" (
    if exist "%LocalAppData%\Programs\Python\Python311\python.exe" (
        "%LocalAppData%\Programs\Python\Python311\python.exe" -m venv .venv311 || exit /b 1
    ) else (
        py -3.11 -m venv .venv311 || exit /b 1
    )
)
if "%CPU%"=="1" (
    ".venv311\Scripts\python.exe" -m pip install -r notebooks\setup\requirements.txt || (pause & exit /b 1)
) else (
    ".venv311\Scripts\python.exe" -m pip install --no-deps torch==2.6.0+cu124 --index-url https://download.pytorch.org/whl/cu124 || (pause & exit /b 1)
    ".venv311\Scripts\python.exe" -m pip install --find-links notebooks\setup -r notebooks\setup\requirements-lock.txt || (pause & exit /b 1)
)
".venv311\Scripts\python.exe" -m pip check || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run sources || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run weight_fetch || (pause & exit /b 1)
".venv311\Scripts\python.exe" app.py --run external_normalization || (pause & exit /b 1)
if not "%QUIET%"=="1" pause
