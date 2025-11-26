from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: str
    message: str
    current_state: dict = None


class RunCodeRequest(BaseModel):
    session_id: str
    task_id: str
    code: str
    language: str
    current_state: dict = None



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
    },
    "0": {
        "id": "0",
        "title": "Сумма двух чисел",
        "description": "Даны два целых числа A и B. Выведите их сумму.",
        "time_limit_seconds": 1,
        "memory_limit_mb": 64,
        "checker_type": "custom",
        "languages": ["python", "cpp", "javascript", "go"],
        "stack": ["python", "cpp", "javascript", "go"],
        "visible_tests": [
            {"id": "t1", "input": "1 2\n", "expected": "3\n"},
            {"id": "t2", "input": "-5 10\n", "expected": "1\n"}
        ],
        "hidden_tests": [
            {"id": "h1", "input": "1000000 1000000\n", "expected": "2000000\n"},
            {"id": "h2", "input": "-100 30\n", "expected": "-70\n"}
        ]
    },
    "1": {
        "id": "1",
        "title": "Удвоить число",
        "description": "Реализуйте функцию solution(x), возвращающую x * 2.",
        "time_limit_seconds": 1,
        "memory_limit_mb": 64,
        "checker_type": "custom",
        "languages": ["python", "cpp", "javascript", "go"],
        "stack": ["python", "cpp", "javascript", "go"],
        "visible_tests": [
            {"id": "t1", "input": "5\n", "expected": "10\n"},
            {"id": "t2", "input": "0\n", "expected": "0\n"}
        ],
        "hidden_tests": [
            {"id": "h1", "input": "-3\n", "expected": "-6\n"},
            {"id": "h2", "input": "100\n", "expected": "200\n"}
        ]
    },
    "2": {
        "id": "2",
        "title": "Максимум из трех чисел",
        "description": "Даны три целых числа A, B и C. Выведите максимальное из них.",
        "time_limit_seconds": 1,
        "memory_limit_mb": 64,
        "checker_type": "custom",
        "languages": ["python", "cpp", "javascript", "go"],
        "stack": ["python", "cpp", "javascript", "go"],
        "visible_tests": [
            {"id": "t1", "input": "1 2 3\n", "expected": "3\n"},
            {"id": "t2", "input": "10 5 8\n", "expected": "10\n"}
        ],
        "hidden_tests": [
            {"id": "h1", "input": "-1 -5 -3\n", "expected": "-1\n"},
            {"id": "h2", "input": "0 0 0\n", "expected": "0\n"},
            {"id": "h3", "input": "1 2 3 4 5\n", "expected": "3\n"},
            {"id": "h4", "input": "100 200 50 75 25\n", "expected": "200\n"}
        ]
    }
}