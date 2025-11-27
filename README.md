# VibeCode-hack
bibas and bobas two dolboebas
# how to run the site

Перейдите в папку docker-images и соберите оттуда:

```cd VibeCode-hack\backend\app\problems_manager\code_run_and_check\docker-images```

```docker build -t sandbox-cpp:latest -f cpp/Dockerfile .```

```docker build -t sandbox-python:latest -f python/Dockerfile .```

- python3 -m venv venv
- source venv/bin/activate
- pip install -r backend/requirements.txt
- cd backend
- uvicorn app.main:app --reload --port 5000
- cd frontend
- python3 -m http.server 5500

- site: http://127.0.0.1:5500



