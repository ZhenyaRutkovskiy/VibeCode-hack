from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # ← важно для фронтенда
from ai_agent_api import router as ai_router

app = FastAPI(title="AI Agent API")  # ← лучше с названием

# CORS для работы с фронтендом
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # или конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai_router)

# Корневой эндпоинт
@app.get("/")
async def root():
    return {"message": "AI Agent API is running"}

# Эндпоинт здоровья
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Запуск приложения
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)