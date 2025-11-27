import json
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

from fastapi import Cookie, Depends, FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .database import engine, get_db
from .problems_manager.code_run_and_check.req_run_code import router as run_router
from .problems_manager.get_task_manager.req_get_task import router as task_router
from .schemas import ChatRequest, RunCodeRequest

from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models
from .seed_data import seed_database
from .admin_api import router as admin_router

app = FastAPI(title="VibeJam Mock API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic-модель `ChatRequest` и TASKS вынесены в `app.schemas`
# Подключаем роутеры, перенесённые в отдельные модули
# app.include_router(run_router)
# app.include_router(task_router)

app.include_router(admin_router, prefix="/api/admin")

@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске"""
    models.Base.metadata.create_all(bind=engine)
    seed_database()

# Filesystem storage (backend/data/tasks.json and backend/data/results.json)
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
TASKS_FILE = DATA_DIR / "tasks.json"
RESULTS_FILE = DATA_DIR / "results.json"


def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not TASKS_FILE.exists():
        with TASKS_FILE.open("w", encoding="utf-8") as f:
            json.dump(list(TASKS.values()), f, ensure_ascii=False, indent=2)
    if not RESULTS_FILE.exists():
        with RESULTS_FILE.open("w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)


def load_tasks_from_file():
    global TASKS
    try:
        if TASKS_FILE.exists():
            with TASKS_FILE.open("r", encoding="utf-8") as f:
                arr = json.load(f)
                normalized = []
                for t in arr:
                    nt = normalize_task(t)
                    if nt:
                        normalized.append(nt)
                TASKS = {t.get("id"): t for t in normalized if t.get("id")}
    except Exception:
        pass
        pass


def save_tasks_to_file():
    ensure_data_dir()
    with TASKS_FILE.open("w", encoding="utf-8") as f:
        json.dump(list(TASKS.values()), f, ensure_ascii=False, indent=2)


def load_results_from_file():
    try:
        if RESULTS_FILE.exists():
            with RESULTS_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        return []
    return []


def append_result_to_file(entry: dict):
    ensure_data_dir()
    results = load_results_from_file() or []
    results.append(entry)
    with RESULTS_FILE.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def _ensure_tests_list(tests):
    if not isinstance(tests, list):
        return []
    out = []
    for i, it in enumerate(tests):
        if not isinstance(it, dict):
            continue
        tid = it.get("id") or f"test-{i + 1}"
        inp = it.get("input") if "input" in it else it.get("stdin", "")
        exp = it.get("expected") if "expected" in it else it.get("output", "")
        out.append({"id": str(tid), "input": str(inp), "expected": str(exp)})
    return out


def normalize_task(raw: Dict):
    if not isinstance(raw, dict):
        return None
    tid = raw.get("id") or raw.get("title") or uuid.uuid4().hex
    title = raw.get("title") or str(tid)
    description = raw.get("description") or ""
    try:
        time_limit_seconds = int(
            raw.get("time_limit_seconds") or raw.get("time_limit") or 1
        )
    except Exception:
        time_limit_seconds = 1
    try:
        memory_limit_mb = int(
            raw.get("memory_limit_mb") or raw.get("memory_limit") or 64
        )
    except Exception:
        memory_limit_mb = 64
    checker_type = raw.get("checker_type") or "custom"
    # prefer `stack` field for allowed languages; fall back to `languages`
    stack = raw.get("stack") or raw.get("languages") or []
    visible_tests = _ensure_tests_list(
        raw.get("visible_tests") or raw.get("tests") or []
    )
    hidden_tests = _ensure_tests_list(raw.get("hidden_tests") or [])
    return {
        "id": str(tid),
        "title": title,
        "description": description,
        "time_limit_seconds": time_limit_seconds,
        "memory_limit_mb": memory_limit_mb,
        "checker_type": checker_type,
        "languages": stack,
        "stack": stack,
        "visible_tests": visible_tests,
        "hidden_tests": hidden_tests,
    }


ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "adminpass")
SESSION_TTL_SECONDS = int(os.getenv("ADMIN_SESSION_TTL", str(60 * 60 * 24)))
ADMIN_SESSIONS_FILE = DATA_DIR / "admin_sessions.json"


def load_sessions_from_file():
    try:
        if ADMIN_SESSIONS_FILE.exists():
            with ADMIN_SESSIONS_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        return {}
    return {}


def save_sessions_to_file(sessions: dict):
    ensure_data_dir()
    with ADMIN_SESSIONS_FILE.open("w", encoding="utf-8") as f:
        json.dump(sessions, f, ensure_ascii=False, indent=2)


def create_session(ttl_seconds: int = SESSION_TTL_SECONDS):
    sessions = load_sessions_from_file()
    sid = uuid.uuid4().hex
    expires = (datetime.utcnow() + timedelta(seconds=ttl_seconds)).isoformat() + "Z"
    sessions[sid] = expires
    save_sessions_to_file(sessions)
    return sid, expires


def invalidate_session(sid: str):
    sessions = load_sessions_from_file()
    if sid in sessions:
        sessions.pop(sid)
        save_sessions_to_file(sessions)
        return True
    return False


def is_session_valid(sid: str):
    if not sid:
        return False
    sessions = load_sessions_from_file()
    exp = sessions.get(sid)
    if not exp:
        return False
    try:
        exp_dt = datetime.fromisoformat(exp.replace("Z", "+00:00"))
        return datetime.utcnow() < exp_dt
    except Exception:
        return False


def verify_admin(auth: str = Header(None, alias="Authorization")):
    # Временная заглушка: если нет токена или он невалидный, все равно пропускаем
    # TODO: Убрать заглушку после настройки нормальной авторизации
    return True
    
    # Оригинальный код (закомментирован)
    # if not auth or not auth.lower().startswith("bearer "):
    #     raise HTTPException(
    #         status_code=401, detail="Missing or invalid Authorization header"
    #     )
    # token = auth.split(" ")[1]
    # if not is_session_valid(token):
    #     raise HTTPException(status_code=401, detail="Invalid or expired admin session")
    # return True


@app.get("/")
async def root():
    return {"msg": "VibeJam Mock API. См. /docs для Swagger UI."}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    text = req.message.strip()

    # Если есть информация о состоянии, используем ее для более умного ответа
    if req.current_state:
        task_info = req.current_state.get("task_info", {})
        test_results = req.current_state.get("test_results", {})
        code_info = req.current_state.get("code", {})

        if "hint" in text.lower() or "подсказ" in text.lower():
            reply = f"Подсказка по задаче '{task_info.get('title', 'Без названия')}': проверьте, что ваша функция корректно обрабатывает граничные случаи. Ваш прогресс: {test_results.get('progress', '0%')}."
        elif "прогресс" in text.lower() or "как дела" in text.lower():
            passed_tests = sum(
                1 for test in test_results.get("tests", []) if test.get("passed", False)
            )
            total_tests = len(test_results.get("tests", []))
            reply = f"Ваш прогресс: {test_results.get('progress', '0%')} ({passed_tests}/{total_tests} тестов пройдено). Язык: {code_info.get('language', 'python')}."
        elif "код" in text.lower() or "программа" in text.lower():
            code_preview = (
                code_info.get("source", "")[:100] + "..."
                if len(code_info.get("source", "")) > 100
                else code_info.get("source", "")
            )
            reply = f"Ваш текущий код на {code_info.get('language', 'python')}:\n```\n{code_preview}\n```\nСовет: проверьте логику и граничные случаи."
        else:
            reply = f"Анализирую ваше сообщение по задаче '{task_info.get('title', 'Без названия')}'. Ваш прогресс: {test_results.get('progress', '0%')}. {text}. Совет: опишите свой подход кратко и проверьте граничные случаи."
    else:
        if "hint" in text.lower() or "подсказ" in text.lower():
            reply = "Подсказка: проверьте, что ваша функция корректно обрабатывает граничные случаи."
        else:
            reply = f"Эхо: {text}. Совет: опишите свой подход кратко и проверьте граничные случаи."

    return {"reply": reply}


@app.get("/api/task/{task_id}")
async def get_task(task_id: str):
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/run_code")
async def run_code(req: RunCodeRequest):
    task = TASKS.get(req.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    code = (req.code or "").lower()
    results = []
    heuristic_pass = ("solution" in code) and ("*" in code or "return x*2" in code)
    for t in (task.get("visible_tests", []) or []) + (
        task.get("hidden_tests", []) or []
    ):
        expected = t.get("expected", "")
        tid = t.get("id") or str(uuid.uuid4().hex)
        if heuristic_pass:
            passed = True
            stdout = expected
        else:
            passed = False
            stdout = ""
    results.append({"test_id": tid, "passed": passed, "stdout": stdout})
    interviewer_comment = (
        "Mock-анализ: проверьте корректность граничных случаев и читаемость кода."
    )
    total_passed = sum(1 for r in results if r["passed"])
    total_tests = len(results)
    language = getattr(req, "language", None) or "python"
    ai_reply = f"Эхо: {req.code[:50]}... Совет: опишите свой подход кратко и проверьте граничные случаи."

    result = {
        "results": results,
        "total_passed": total_passed,
        "total_tests": total_tests,
        "interviewer_comment": interviewer_comment,
        "language": language,
        "ai_reply": ai_reply,
        "meta_info": "pipiska",
    }
    return result


ensure_data_dir()
load_tasks_from_file()


@app.post("/api/admin/tasks")
async def admin_upload_tasks(tasks_list: List[Dict], ok: bool = Depends(verify_admin)):
    global TASKS
    new = {}
    for raw in tasks_list:
        t = normalize_task(raw)
        if not t:
            continue
        new[t["id"]] = t
    TASKS = new
    try:
        save_tasks_to_file()
    except Exception:
        pass
    return {"status": "ok", "tasks_count": len(TASKS)}


@app.post("/api/admin/login")
async def admin_login(payload: Dict):
    username = payload.get("username") if isinstance(payload, dict) else None
    pwd = payload.get("password") if isinstance(payload, dict) else None
    
    # Временная заглушка: всегда пропускаем admin/adminpass
    if username == "admin" and pwd == "adminpass":
        return {"status": "ok", "token": "dummy-token", "expires_at": "2099-12-31T23:59:59Z"}
    
    # Оригинальная проверка (можно оставить для других комбинаций)
    if not username or not pwd or username != ADMIN_USERNAME or pwd != ADMIN_PASSWORD:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    sid, expires = create_session()
    return {"status": "ok", "token": sid, "expires_at": expires}


@app.post("/api/admin/logout")
async def admin_logout(auth: str = Header(None, alias="Authorization")):
    if not auth or not auth.lower().startswith("bearer "):
        raise HTTPException(
            status_code=400, detail="Missing or invalid Authorization header"
        )
    token = auth.split(" ")[1]
    ok = invalidate_session(token)
    return {"status": "ok", "invalidated": ok}


@app.get("/api/admin/tasks")
async def admin_list_tasks(ok: bool = Depends(verify_admin)):
    try:
        if TASKS_FILE.exists():
            with TASKS_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
                return data
    except Exception:
        pass
    return list(TASKS.values())


@app.get("/api/admin/results")
async def admin_get_results(ok: bool = Depends(verify_admin)):
    try:
        return load_results_from_file()
    except Exception:
        sample = []
        for i, (tid, t) in enumerate(TASKS.items()):
            sample.append(
                {
                    "candidate": f"Кандидат {i + 1}",
                    "task_id": tid,
                    "total_passed": 1,
                    "total_tests": (
                        len(t.get("visible_tests", [])) + len(t.get("hidden_tests", []))
                    )
                    or 2,
                    "interviewer_comment": "Mock result from admin endpoint",
                    "timestamp": "2025-01-01T00:00:00Z",
                }
            )
        return sample


@app.post("/api/admin/results")
async def admin_store_results(results: List[Dict], ok: bool = Depends(verify_admin)):
    now = datetime.utcnow().isoformat() + "Z"
    for r in results:
        if "timestamp" not in r:
            r["timestamp"] = now
        append_result_to_file(r)
    return {"status": "ok", "stored": len(results)}


# === ДОБАВЛЯЕМ НОВЫЕ ЭНДПОЙНТЫ ДЛЯ РАБОТЫ С БД ===


@app.post("/api/start_interview")
async def start_interview(user_data: dict, db: Session = Depends(get_db)):
    """Начало нового интервью с сохранением в БД"""
    # Создаем пользователя
    user = models.User(
        email=user_data.get("email", "test@example.com"),
        name=user_data.get("name", "Test User"),
        level=user_data.get("level", "junior"),
    )
    db.add(user)
    db.flush()  # Получаем user_id

    # Создаем сессию интервью
    interview = models.Interview(
        user_id=user.id,
        task_id=1,  # Пока используем первую задачу из БД
    )
    db.add(interview)
    db.commit()

    return {
        "interview_id": interview.interview_id,
        "message": "Interview started successfully",
    }


@app.get("/api/db/tasks")
async def get_db_tasks(db: Session = Depends(get_db)):
    """Получение всех задач из БД"""
    tasks = db.query(models.Task).all()
    return {"tasks": tasks}


@app.post("/api/db/chat")
async def db_chat(req: ChatRequest, db: Session = Depends(get_db)):
    """Чат с сохранением в БД"""
    try:
        interview_id = int(req.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID")

    db_interview = (
        db.query(models.Interview)
        .filter(models.Interview.interview_id == interview_id)
        .first()
    )
    if not db_interview:
        raise HTTPException(status_code=404, detail="Interview session not found")

    # Сохраняем сообщение пользователя
    user_message = models.ChatMessage(
        interview_id=interview_id, is_from_user=True, message_text=req.message
    )
    db.add(user_message)

    # Получаем ответ от ИИ (пока используем вашу существующую логику)
    text = req.message.strip()
    if "hint" in text.lower() or "подсказ" in text.lower():
        ai_reply = "Подсказка: проверьте, что ваша функция корректно обрабатывает граничные случаи."
    else:
        ai_reply = f"Эхо: {text}. Совет: опишите свой подход кратко и проверьте граничные случаи."

    # Сохраняем ответ ИИ
    ai_message = models.ChatMessage(
        interview_id=interview_id, is_from_user=False, message_text=ai_reply
    )
    db.add(ai_message)
    db.commit()

    return {"reply": ai_reply}


@app.get("/api/db/status")
async def db_status(db: Session = Depends(get_db)):
    """Проверка подключения к БД"""
    try:
        # Пробуем получить количество задач
        task_count = db.query(models.Task).count()
        user_count = db.query(models.User).count()
        return {
            "status": "connected",
            "tasks_count": task_count,
            "users_count": user_count,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=5000, reload=True)
