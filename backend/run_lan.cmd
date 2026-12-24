@echo off
cd /d "%~dp0"
set "PY=E:\web_venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
echo Starting backend on 0.0.0.0:8000 (LAN / real device)
echo Set app.js baseUrl to http://YOUR_LAN_IP:8000
echo Press Ctrl+C to stop.
"%PY%" -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
