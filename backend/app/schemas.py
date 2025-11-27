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
            {"id": "h1", "input": "100", "expected": "200"}
        ]
    }
}