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

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from schemas import ChatRequest
from problems_manager.code_run_and_check.req_run_code import router as run_router
from problems_manager.get_task_manager.req_get_task import router as task_router

app = FastAPI(title="VibeJam Mock API")

# Разрешить CORS (полезно при разработке фронтенда на другом порту)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для продакшна сузьте список хостов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic-модель `ChatRequest` и TASKS вынесены в `app.schemas`
# Подключаем роутеры, перенесённые в отдельные модули
app.include_router(run_router)
app.include_router(task_router)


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


# --- Запуск через 'uvicorn backend.app.main:app --reload --port 8000' ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
