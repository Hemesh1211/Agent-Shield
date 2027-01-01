@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
if not exist .venv\ready21 (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
  echo ok > .venv\ready21
)
echo Open http://127.0.0.1:8000 after startup. Press Ctrl+C to stop.
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
:fail
pause
