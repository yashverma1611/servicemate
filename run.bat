@echo off
title ServiceMate Django Launcher
color 0e
cd /d "%~dp0"

echo =========================================================
echo       Starting ServiceMate (Django 5.0 Platform)
echo =========================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in your system PATH!
    echo.
    echo To fix this:
    echo   1. Install Python 3.12 (Check "Add Python to PATH" during installation)
    echo   2. Or run setup_environment.bat in the parent directory.
    echo   3. Or double-click demo\index.html to view the instant working demo in your browser!
    echo.
    start "" "demo\index.html"
    pause
    exit /b
)

echo Installing dependencies...
pip install -r requirements.txt

echo Applying database migrations...
python manage.py migrate

echo Bootstrapping sample service categories and providers...
python seed_data.py

echo Starting Django server on http://localhost:8000...
start "" "http://localhost:8000"
python manage.py runserver
pause
