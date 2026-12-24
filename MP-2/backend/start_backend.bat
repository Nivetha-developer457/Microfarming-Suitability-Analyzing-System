@echo off
REM Start the Flask backend with the backend-local virtual environment

echo.
echo ======================================================================
echo STARTING PLANT HEALTH BACKEND WITH TRAINED MODEL
echo ======================================================================
echo.

REM Set environment variable to suppress TensorFlow warnings
set TF_ENABLE_ONEDNN_OPTS=0

REM Navigate to backend directory
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0venv\Scripts\python.exe"

if not exist "%PYTHON_EXE%" (
    echo [-] Error: Python virtual environment not found at:
    echo     %PYTHON_EXE%
    echo.
    echo Run setup_venv.bat or create the backend venv first.
    pause
    exit /b 1
)

echo [+] Verifying model is loaded...
"%PYTHON_EXE%" verify_model.py -q

if errorlevel 1 (
    echo [!] Warning: Model verification failed
    echo.
)

echo.
echo [+] Starting Flask backend on http://localhost:5000
echo [+] Press Ctrl+C to stop the server
echo.
echo ======================================================================
echo.

REM Start the Flask app
"%PYTHON_EXE%" app.py

pause
