@echo off
echo Starting Todo Application...
echo.

echo [1/2] Starting Backend Server...
cd backend
start cmd /k "title Backend Server && venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"
cd ..

timeout /t 3 /nobreak > nul

echo [2/2] Starting Frontend Server...
cd frontend
start cmd /k "title Frontend Server && npm run dev"
cd ..

echo.
echo ========================================
echo Todo Application is starting!
echo ========================================
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press any key to exit this window...
pause > nul
