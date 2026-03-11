#!/bin/bash
# HMS Setup and Run Script
# Project: Hospital Management System
# Roll Number: 24F2008447

echo "=========================================="
echo "  Hospital Management System - HMS"
echo "  Roll No: 24F2008447"
echo "=========================================="

# Backend setup
echo ""
echo "[1/4] Setting up Python backend..."
cd backend

if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate

pip install -r requirements.txt -q

# Copy .env if not exists
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "  ✅ .env created from template"
fi

# Initialize database and start app
echo ""
echo "[2/4] Initializing database..."
python3 -c "
from app import app, init_db
with app.app_context():
    init_db()
print('Database initialized!')
"

echo ""
echo "[3/4] Starting Flask backend on http://localhost:5000 ..."
python3 app.py &
BACKEND_PID=$!
echo "  Backend PID: $BACKEND_PID"

# Frontend setup
echo ""
echo "[4/4] Setting up Vue.js frontend..."
cd ../frontend
npm install -q
echo "  Starting frontend on http://localhost:8080 ..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "=========================================="
echo "  ✅ HMS is running!"
echo ""
echo "  Frontend: http://localhost:8080"
echo "  Backend:  http://localhost:5000"
echo ""
echo "  Default Admin Credentials:"
echo "  Username: admin"
echo "  Password: Admin@123"
echo "=========================================="
echo ""
echo "Press Ctrl+C to stop all services"

wait $BACKEND_PID $FRONTEND_PID
