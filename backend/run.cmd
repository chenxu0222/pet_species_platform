@echo off
cd /d "%~dp0"
set "PY=E:\web_venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
echo Starting backend on http://127.0.0.1:8000
echo API docs: http://127.0.0.1:8000/docs
echo Press Ctrl+C to stop.
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
