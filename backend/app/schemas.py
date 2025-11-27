from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class TestCase(BaseModel):
    id: Optional[str] = None
    input: str
    expected: str

    class Config:
        extra = "allow"

class TaskCreate(BaseModel):
    id: Optional[str] = None
    title: str
    description: Optional[str] = ""
    level: Optional[str] = "medium"
    category: Optional[str] = "algorithms"
    time_limit_seconds: Optional[int] = 1
    memory_limit_mb: Optional[int] = 64
    checker_type: Optional[str] = "custom"
    stack: Optional[List[str]] = ["python"]
    visible_tests: Optional[List[TestCase]] = []
    hidden_tests: Optional[List[TestCase]] = []
    solution_code: Optional[str] = ""

    class Config:
        extra = "allow"

class AdminLogin(BaseModel):
    username: str
    password: str

class TaskResponse(BaseModel):
    task_id: int
    id: Optional[str]
    title: str
    description: Optional[str] = ""
    level: Optional[str] = "medium"
    category: Optional[str] = "algorithms"
    time_limit_seconds: Optional[int] = 1
    memory_limit_mb: Optional[int] = 64
    checker_type: Optional[str] = "custom"
    stack: Optional[List[str]] = ["python"]
    visible_tests: Optional[List[Dict]] = []
    hidden_tests: Optional[List[Dict]] = []
    solution_code: Optional[str] = ""

# Добавьте эти недостающие схемы:
class ChatRequest(BaseModel):
    message: str
    interview_id: Optional[int] = None
    user_id: Optional[int] = None

class RunCodeRequest(BaseModel):
    code: str
    language: str = "python"
    task_id: str

class CodeExecutionResult(BaseModel):
    success: bool
    output: str
    error: Optional[str] = None
    tests_passed: Optional[int] = 0
    total_tests: Optional[int] = 0

class InterviewCreate(BaseModel):
    user_id: int
    task_id: int
    start_time: Optional[str] = None

class UserCreate(BaseModel):
    name: str
    email: str

# Mock данные для задач
TASKS = {
    "task-1": {
        "id": "task-1",
        "title": "Удвоить число",
        "description": "Реализуйте функцию solution(x), возвращающую x * 2",
        "visible_tests": [
            {"id": "t1", "input": "2", "expected": "4"},
            {"id": "t2", "input": "5", "expected": "10"}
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