@echo off
REM Quick Start Script for Landscaping Manager
REM This script sets up and runs the application

setlocal enabledelayedexpansion

echo.
echo ============================================
echo   Landscaping Business Manager - Quick Start
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Set current directory to script location
cd /d "%~dp0"

REM Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Installing dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

REM Initialize database
echo.
echo Initializing database...
python -c "from database import init_database; init_database(); print('Database initialized successfully!')"
if errorlevel 1 (
    echo Warning: Database initialization had issues, but continuing...
)

REM Start the backend
echo.
echo ============================================
echo Starting Backend Server...
echo ============================================
echo.
echo Backend is running at: http://localhost:5000
echo.
echo Open frontend:
echo   Windows: start file:///c:/dev/GScape/landscaping-manager/frontend/index.html
echo   Or open in browser manually: c:\dev\GScape\landscaping-manager\frontend\index.html
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

endlocal
pause
