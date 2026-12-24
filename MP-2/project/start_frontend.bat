@echo off
REM Start the frontend development server
REM Navigate to the project directory

echo.
echo ======================================================================
echo STARTING PLANT HEALTH FRONTEND (React/TypeScript with Vite)
echo ======================================================================
echo.

REM Navigate to project directory
cd /d "%~dp0\..\..\project"

if not exist "node_modules" (
    echo [!] node_modules not found. Installing dependencies...
    call npm install
)

echo [+] Starting development server on http://localhost:5173
echo [+] Press Ctrl+C to stop the server
echo.
echo ======================================================================
echo.

REM Start the dev server
npm run dev

pause
