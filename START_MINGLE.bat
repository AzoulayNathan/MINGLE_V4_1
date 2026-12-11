@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
if not exist .venv\Scripts\python.exe (
  %PY% -m venv .venv
  if errorlevel 1 goto fail
)
.venv\Scripts\python.exe -c "import qrcode, PIL" >nul 2>nul
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  if errorlevel 1 goto fail
)
.venv\Scripts\python.exe launch_demo.py
if errorlevel 1 goto fail
pause
exit /b 0
:fail
echo MINGLE startup failed. Check the message above, Python 3.11+ and internet access for first installation.
pause
exit /b 1
