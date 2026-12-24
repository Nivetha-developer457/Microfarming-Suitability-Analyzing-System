@echo off
REM All-in-one launcher for the Plant Health project with trained model

title Plant Health Running...

echo.
echo ======================================================================
echo PLANT HEALTH SYSTEM LAUNCHER
echo Trained Tomato Disease Model - Python 3.13
echo ======================================================================
echo.

REM Check if backend venv exists
if not exist "MP-2\backend\venv\Scripts\python.exe" (
    echo [-] ERROR: Backend Python environment not found at: MP-2\backend\venv
    echo [!] Please run MP-2\setup_venv.bat first to create the environment
    pause
    exit /b 1
)

echo [*] This will launch both backend and frontend
echo [*] Two terminal windows will open
echo [*] Press Ctrl+C in either window to stop that service
echo.
pause

REM Start backend in new window
echo [+] Starting backend (Flask) on http://localhost:5000...
start "Plant Health Backend" cmd.exe /k "cd /d "%~dp0MP-2\backend" && "%~dp0MP-2\backend\venv\Scripts\python.exe" app.py"

REM Wait a bit for backend to start
timeout /t 3 /nobreak

REM Start frontend in new window  
echo [+] Starting frontend (Vite) on http://localhost:5173...
start "Plant Health Frontend" cmd.exe /k "cd /d "%~dp0MP-2\project"" & npm run dev"

REM Wait a bit for frontend to start
timeout /t 3 /nobreak

echo.
echo ======================================================================
echo SERVICES STARTED!
echo ======================================================================
echo.
echo Backend:  http://localhost:5000   (Flask API)
echo Frontend: http://localhost:5173   (React App)
echo.
echo Open http://localhost:5173 in your browser to access the application
echo.
echo To stop services:
echo   - Close the backend window (cmd window showing Flask logs)
echo   - Close the frontend window (cmd window showing npm/Vite logs)
echo.
echo ======================================================================
echo.

echo To test the disease detection:
echo   1. Click on "Plant Health Upload" in the app
echo   2. Upload a tomato leaf image  
echo   3. View the disease prediction with confidence score
echo.

timeout /t 3 /nobreak
