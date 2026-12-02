@echo off
setlocal
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
if /i "%~1"=="test" (
    python -m unittest discover -s "%~dp0tests" -v
) else (
    python "%~dp0src\main.py" %*
)
