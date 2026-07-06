@echo off
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not added to PATH.
    echo Install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

python main.py
if errorlevel 1 pause
