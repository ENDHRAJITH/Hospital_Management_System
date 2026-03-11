@echo off
echo ========================================
echo   Hospital Management System - HMS
echo   Roll No: 24F2008447
echo ========================================

REM Backend setup
echo.
echo [1/4] Setting up Python backend...
cd backend

if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate

pip install -r requirements.txt -q

REM Copy .env if not exists
if not exist .env (
    copy .env.example .env
    echo   ✅ .env created from template
)

REM Initialize database
echo.
echo [2/4] Initializing database...
python init_db.py

REM Start backend
echo.
echo [3/4] Starting Flask backend on http://localhost:5000 ...
start python app.py

REM Frontend setup
echo.
echo [4/4] Setting up Vue.js frontend...
cd ../frontend
npm install -q
echo Starting frontend on http://localhost:8080 ...
start npm run dev

echo.
echo HMS is running!
echo Backend: http://localhost:5000
echo Frontend: http://localhost:8080
echo Admin login: admin / Admin@123
pause