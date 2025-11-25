cd backend
uvicorn app.main:app --reload --port 5000
cd ..
cd frontend
python -m http.server 3000 --bind 127.0.0.1

PAUSE
