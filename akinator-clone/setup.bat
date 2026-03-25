@echo off
REM Quick start script for local development on Windows

echo 🎮 Akinator Clone - Local Setup
echo ===============================

REM Backend setup
echo.
echo 📦 Setting up backend...
cd apps\api

if not exist "venv" (
    echo   Creating virtual environment...
    python -m venv venv
)

echo   Activating virtual environment...
call venv\Scripts\activate.bat

echo   Installing dependencies...
pip install -q -r requirements.txt

echo   Seeding database...
python -m app.jobs.seed_data

cd ..\..

REM Frontend setup
echo.
echo 🎨 Setting up frontend...
cd apps\web

if not exist "node_modules" (
    echo   Installing dependencies...
    npm install -q
)

cd ..\..

echo.
echo ✅ Setup complete!
echo.
echo 📝 Next steps:
echo   1. Start backend:  cd apps\api ^&^& python -m uvicorn app.main:app --reload
echo   2. Start frontend: cd apps\web ^&^& npm run dev
echo.
echo 🎮 Open http://localhost:3000 in your browser
