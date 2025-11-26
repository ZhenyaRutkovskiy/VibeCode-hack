from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: str
    message: str


class RunCodeRequest(BaseModel):
    session_id: str
    task_id: str
    code: str
    language: str



# Mock-хранилище задач (shared)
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