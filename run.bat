@echo off
start "Backend" cmd /k "cd backend && uvicorn app.main:app --reload --port 5000"
timeout /t 3
start "Frontend" cmd /k "cd frontend && python -m http.server 3000 --bind 127.0.0.1"

PAUSE
