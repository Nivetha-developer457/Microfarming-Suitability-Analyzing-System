@echo off
REM Fix Python Version - Create venv with Python 3.13 and install TensorFlow
REM Uses py -3.13 to access Python 3.13

cd /d "d:\Nivetha\Mini Project  2\MP-2"

echo.
echo ==========================================
echo Python 3.13 Environment Setup
echo ==========================================
echo.

REM Verify Python 3.13 is available
echo [1/5] Verifying Python 3.13...
py -3.13 --version
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python 3.13 not found
    pause
    goto :eof
)
echo ✅ Python 3.13 verified

REM Backup old venv
echo.
echo [2/5] Backing up old venv...
if exist .venv_backup (
    rmdir /s /q .venv_backup >nul 2>&1
)
if exist .venv (
    rename .venv .venv_backup
    echo ✅ Old venv backed up
)

REM Create new venv with Python 3.13
echo.
echo [3/5] Creating venv with Python 3.13...
py -3.13 -m venv .venv
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to create venv
    pause
    goto :failed
)
echo ✅ Venv created

REM Activate and install dependencies
echo.
echo [4/5] Installing TensorFlow and dependencies...
call .venv\Scripts\activate.bat
echo Upgrading pip...
python -m pip install --upgrade pip --quiet >nul 2>&1
echo Installing packages...
pip install -r backend/requirements.txt --quiet
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to install dependencies
    pause
    goto :failed
)
echo ✅ All packages installed

REM Verify TensorFlow
echo.
echo [5/5] Verifying TensorFlow...
python -c "import tensorflow as tf; print(f'✅ TensorFlow {tf.__version__} ready!')"
if %ERRORLEVEL% NEQ 0 (
    echo ❌ TensorFlow verification failed
    pause
    goto :failed
)

echo.
echo ==========================================
echo ✅ SETUP COMPLETE!
echo ==========================================
echo.
echo Your new environment is ready with:
echo   - Python 3.13.2
echo   - TensorFlow 2.x
echo   - All dependencies
echo.
echo Next: Start the backend and test Late Blight detection!
echo.
pause
goto :eof

:failed
echo.
echo ==========================================
echo ❌ Setup failed - check errors above
echo ==========================================
echo.
pause
