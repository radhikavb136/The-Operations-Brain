@echo off
echo Starting The Operations Brain Demo...
echo.

echo Step 1: Starting Backend Server...
start "Backend Server" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo Step 2: Setting up demo data...
cd backend
python setup_demo.py
cd ..

echo Step 3: Starting Frontend...
cd frontend
start "Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo Demo Started Successfully!
echo ========================================
echo Backend API: http://localhost:8000
echo Frontend:    http://localhost:5173
echo API Docs:    http://localhost:8000/docs
echo.
echo Press any key to stop all servers...
pause >nul

echo Stopping servers...
taskkill /F /FI "WINDOWTITLE eq Backend Server*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq Frontend*" >nul 2>&1
echo Servers stopped.
