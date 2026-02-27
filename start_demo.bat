@echo off
REM Quick Start Script for Windows - Demo Mode
REM ============================================

echo.
echo ========================================
echo   AI Energy Optimizer - Demo Mode
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo Checking dependencies...
pip install -q streamlit fastapi uvicorn plotly pandas requests python-dotenv pydantic
echo.

REM Set demo mode
set DEMO_MODE=true

echo ========================================
echo   Starting Application
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Dashboard: http://localhost:8501
echo API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the servers
echo ========================================
echo.

REM Start backend in background
start "AI Energy Optimizer - Backend" cmd /k "venv\Scripts\activate.bat && python app_with_demo.py"

REM Wait a bit for backend to start
timeout /t 3 /nobreak > nul

REM Start frontend
start "AI Energy Optimizer - Dashboard" cmd /k "venv\Scripts\activate.bat && streamlit run enhanced_streamlit_app.py"

echo.
echo Both servers are starting...
echo Check the new windows that opened!
echo.
pause
