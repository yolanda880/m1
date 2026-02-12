@echo off
echo ========================================
echo Todo Application Setup
echo ========================================
echo.

echo [1/4] Setting up Backend...
cd backend
echo Creating Python virtual environment...
python -m venv venv
call venv\Scripts\activate
echo Installing Python dependencies...
pip install -r requirements.txt
cd ..
echo Backend setup complete!
echo.

echo [2/4] Setting up Frontend...
cd frontend
echo Installing Node.js dependencies...
call npm install
cd ..
echo Frontend setup complete!
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application, run: start.bat
echo.
echo Or manually:
echo   Backend:  cd backend ^&^& venv\Scripts\activate ^&^& uvicorn app.main:app --reload
echo   Frontend: cd frontend ^&^& npm run dev
echo.
pause
