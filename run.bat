@echo off
cd /d "%~dp0"

echo Starting backend...
cd backend
if not exist venv (
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)
start "Backend" cmd /k "uvicorn app.main:app --reload --port 8000"
cd ..

timeout /t 2 /nobreak >nul

echo Starting frontend...
cd frontend
if not exist node_modules (
    call npm install
)
start "Frontend" cmd /k "npm run dev"
cd ..

timeout /t 3 /nobreak >nul
start http://localhost:5173

echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
pause
