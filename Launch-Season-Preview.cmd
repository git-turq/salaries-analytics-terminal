@echo off
setlocal
pushd "%~dp0"

echo After Dash says it is running, open http://127.0.0.1:8051/ in Chrome or Edge.
echo Keep this window open while using the preview.
echo.

if exist "..\Analytics Terminal\.venv\Scripts\python.exe" (
    "..\Analytics Terminal\.venv\Scripts\python.exe" main.py
) else (
    set "UV_PROJECT_ENVIRONMENT=%LOCALAPPDATA%\NBA-Salary-Production-Tool\Season-Preview-venv"
    set "UV_LINK_MODE=copy"
    uv run --locked main.py
)

if errorlevel 1 pause
popd
