"""
backend/app/main.py

Простейший mock-backend для VibeJam (FastAPI).
Эндпойнты:
 - POST /api/chat       -> обработчик чата (mock-ответ)
 - GET  /api/task/{id}  -> возвращает тестовое задание (mock)
 - POST /api/run_code   -> mock-раннер (НЕ выполняет код, даёт упрощённую проверку)

Важно: в реальном приложении исполнение пользовательского кода должно происходить
в изолированном sandbox (Docker, Judge0 и т.д.). Этот файл предназначен только
для локальной разработки и демонстрации фронтенда.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from sqlalchemy.orm import Session

# Импортируем настройки БД и модели
from .database import engine, get_db
from . import models

# Создаем таблицы в БД (если их нет)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="VibeJam Mock API")

# Разрешить CORS (полезно при разработке фронтенда на другом порту)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для продакшна сузьте список хостов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic-модели запросов
class ChatRequest(BaseModel):
    session_id: str
    message: str


class RunCodeRequest(BaseModel):
    session_id: str
    task_id: str
    code: str
    language: str


# Mock-хранилище задач
TASKS = {
    "task-1": {
        "id": "task-1",
        "title": "Удвоить число",
        "description": "Реализуйте функцию solution(x), возвращающую x * 2",
        "visible_tests": [
            {"id": "t1", "input": "2", "expected": "4"},
            {"id": "t2", "input": "5", "expected": "10"},
        ],
        "hidden_tests": [
            {"id": "h1", "input": "100", "expected": "200"},
        ],
    }
}


@app.get("/")
async def root():
    return {"msg": "VibeJam Mock API. См. /docs для Swagger UI."}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """
    Mock-обработчик чата.
    Возвращает простое эхо и короткую подсказку.
    В реальной системе это проксирует запрос к Scibox/OpenAI LLM.
    """
    text = req.message.strip()
    # Простая логика для демонстрации: если в сообщении есть слово 'hint', даём hint.
    if "hint" in text.lower() or "подсказ" in text.lower():
        reply = "Подсказка: проверьте, что ваша функция корректно обрабатывает граничные случаи."
    else:
        reply = f"Эхо: {text}. Совет: опишите свой подход кратко и проверьте граничные случаи."
    return {"reply": reply}


@app.get("/api/task/{task_id}")
async def get_task(task_id: str):
    """
    Возвращает задачу с видимыми тестами.
    """
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/run_code")
async def run_code(req: RunCodeRequest):
    """
    MOCK runner:
    - НЕ выполняет код;
    - использует простую эвристику для оценки (проверяет наличие 'solution' и умножения);
    - формирует список результатов для видимых и скрытых тестов.
    """
    task = TASKS.get(req.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    code = (req.code or "").lower()

    results = []
    # Эвристика: считаем тест пройденным, если в коде встречается 'solution' и '*'
    heuristic_pass = ("solution" in code) and ("*" in code or "return x*2" in code)

    for t in task["visible_tests"] + task["hidden_tests"]:
        if heuristic_pass:
            passed = True
            stdout = t["expected"]
        else:
            passed = False
            stdout = ""
        results.append({"test_id": t["id"], "passed": passed, "stdout": stdout})

    interviewer_comment = "Mock-анализ: проверьте корректность граничных случаев и читаемость кода."

    # Подсчёт пройденных видимых тестов (для фронтенда)
    total_passed = sum(1 for r in results if r["passed"])
    total_tests = len(results)

    return {
        "results": results,
        "total_passed": total_passed,
        "total_tests": total_tests,
        "interviewer_comment": interviewer_comment,
    }


# === ДОБАВЛЯЕМ НОВЫЕ ЭНДПОЙНТЫ ДЛЯ РАБОТЫ С БД ===

@app.post("/api/start_interview")
async def start_interview(user_data: dict, db: Session = Depends(get_db)):
    """Начало нового интервью с сохранением в БД"""
    # Создаем пользователя
    user = models.User(
        email=user_data.get("email", "test@example.com"),
        name=user_data.get("name", "Test User"),
        level=user_data.get("level", "junior")
    )
    db.add(user)
    db.flush()  # Получаем user_id

    # Создаем сессию интервью
    interview = models.Interview(
        user_id=user.id,
        task_id=1  # Пока используем первую задачу из БД
    )
    db.add(interview)
    db.commit()

    return {
        "interview_id": interview.interview_id,
        "message": "Interview started successfully"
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

    db_interview = db.query(models.Interview).filter(models.Interview.interview_id == interview_id).first()
    if not db_interview:
        raise HTTPException(status_code=404, detail="Interview session not found")

    # Сохраняем сообщение пользователя
    user_message = models.ChatMessage(
        interview_id=interview_id,
        is_from_user=True,
        message_text=req.message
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
        interview_id=interview_id,
        is_from_user=False,
        message_text=ai_reply
    )
    db.add(ai_message)
    db.commit()

    return {"reply": ai_reply}


# --- Запуск через 'uvicorn backend.app.main:app --reload --port 8000' ---
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
