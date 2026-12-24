@echo off
REM Fix Python Version - Downgrade to 3.13
REM This script recreates the venv with Python 3.13 and reinstalls dependencies

cd /d "d:\Nivetha\Mini Project  2\MP-2"

echo.
echo ==========================================
echo Python Version Fix Script
echo ==========================================
echo.

REM Check if Python 3.13 is available
echo [1/5] Checking for Python 3.13...
where python3.13 >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python 3.13 NOT found!
    echo.
    echo Please download Python 3.13 from:
    echo   https://www.python.org/downloads/
    echo.
    echo Download "Python 3.13.x" and install it
    echo IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    pause
    goto :eof
)

echo ✅ Python 3.13 found!
python3.13 --version

REM Backup old venv
echo.
echo [2/5] Backing up old venv...
if exist .venv_backup (
    rmdir /s /q .venv_backup
)
if exist .venv (
    rename .venv .venv_backup
    echo ✅ Old venv backed up as .venv_backup
)

REM Create new venv with Python 3.13
echo.
echo [3/5] Creating new venv with Python 3.13...
python3.13 -m venv .venv
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to create venv
    goto :failed
)
echo ✅ Venv created

REM Activate and upgrade pip
echo.
echo [4/5] Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
pip install -r backend/requirements.txt --quiet
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to install dependencies
    goto :failed
)
echo ✅ Dependencies installed

REM Verify TensorFlow
echo.
echo [5/5] Verifying TensorFlow installation...
python -c "import tensorflow as tf; print(f'✅ TensorFlow {tf.__version__} installed!')"
if %ERRORLEVEL% NEQ 0 (
    echo ❌ TensorFlow failed to load
    goto :failed
)

echo.
echo ==========================================
echo ✅ SUCCESS! Python 3.13 is ready
echo ==========================================
echo.
echo Next steps:
echo   1. Start backend:  python backend/app.py
echo   2. Test Late Blight: python test_final.py
echo.
pause
goto :eof

:failed
echo.
echo ==========================================
echo ❌ FAILED - See errors above
echo ==========================================
echo.
pause
