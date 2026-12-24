@echo off
REM Recreate virtual environment with Python 3.13
echo ======================================================================
echo PYTHON 3.13 VIRTUAL ENVIRONMENT SETUP
echo ======================================================================
echo.

REM Remove old venv
echo Removing old virtual environment...
if exist ".venv" (
    rmdir /s /q ".venv"
    echo Removed .venv
) else (
    echo .venv not found
)

echo.
echo Creating new virtual environment with Python 3.13...
py -3.13 -m venv .venv

if %errorlevel% neq 0 (
    echo Error: Python 3.13 not found. Please install Python 3.13.
    pause
    exit /b 1
)

echo Done creating venv!
echo.
echo Upgrading pip...
call .venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel -q

echo.
echo Installing dependencies...
call .venv\Scripts\pip.exe install -r MP-2/backend/requirements.txt

echo.
echo ======================================================================
echo SETUP COMPLETE!
echo ======================================================================
echo.
echo Next steps:
echo   1. Close any open terminals
echo   2. In VS Code, restart the Python language server (Ctrl+Shift+P, "Python: Restart Language Server")
echo   3. Run the verification: .venv\Scripts\python.exe MP-2\backend\verify_model.py
echo.
pause
