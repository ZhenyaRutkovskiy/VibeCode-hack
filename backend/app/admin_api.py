from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Any
from .database import get_db
from . import models, schemas
import json

router = APIRouter(tags=["admin"])

# Mock admin credentials
ADMIN_CREDENTIALS = {
    "admin": "adminpass"
}


@router.post("/login")
async def admin_login(credentials: schemas.AdminLogin, db: Session = Depends(get_db)):
    if credentials.username == "admin" and credentials.password == "adminpass":
        return {
            "status": "success",
            "message": "Login successful",
            "token": "admin-token-12345"
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")


@router.get("/check-auth")
async def check_auth():
    """Простая проверка авторизации"""
    return {"status": "authenticated"}


@router.post("/tasks")
async def create_tasks_bulk(tasks_data: List[dict], db: Session = Depends(get_db)):
    """Загрузить несколько задач сразу (исправленная версия)"""
    created_count = 0
    errors = []

    print(f"Получено задач: {len(tasks_data)}")

    for i, task_data in enumerate(tasks_data):
        try:
            print(f"Обработка задачи {i + 1}: {task_data.get('title', 'No title')}")

            # ДЕБАГ: выводим структуру полученных данных
            print(f"Структура задачи {i + 1}:")
            print(f"  - ID: {task_data.get('id')}")
            print(f"  - Title: {task_data.get('title')}")
            print(f"  - Level: {task_data.get('level')}")
            print(f"  - Category: {task_data.get('category')}")
            print(f"  - Time limit: {task_data.get('time_limit_seconds')}")
            print(f"  - Memory limit: {task_data.get('memory_limit_mb')}")
            print(f"  - Visible tests: {len(task_data.get('visible_tests', []))}")
            print(f"  - Hidden tests: {len(task_data.get('hidden_tests', []))}")

            # Преобразуем тесты в правильный формат для БД
            public_tests = []
            hidden_tests = []

            # Обрабатываем видимые тесты
            visible_tests = task_data.get('visible_tests', [])
            if visible_tests:
                for j, test in enumerate(visible_tests):
                    public_tests.append({
                        "id": test.get('id') or f"t{j + 1}",
                        "input": test.get('input', ''),
                        "expected": test.get('expected', '')
                    })

            # Обрабатываем скрытые тесты
            hidden_tests_list = task_data.get('hidden_tests', [])
            if hidden_tests_list:
                for j, test in enumerate(hidden_tests_list):
                    hidden_tests.append({
                        "id": test.get('id') or f"h{j + 1}",
                        "input": test.get('input', ''),
                        "expected": test.get('expected', '')
                    })

            # Получаем значения с правильными fallback'ами
            title = task_data.get('title', 'Без названия')
            level = task_data.get('level', 'medium')
            description = task_data.get('description', '')
            category = task_data.get('category', 'algorithms')
            time_limit = task_data.get('time_limit_seconds', 1)
            memory_limit = task_data.get('memory_limit_mb', 64)
            stack = task_data.get('stack', ['python'])
            checker_type = task_data.get('checker_type', 'custom')
            solution_code = task_data.get('solution_code', '')

            # Создаем задачу в БД
            db_task = models.Task(
                title=title,
                level=level,
                description=description,
                category=category,
                public_tests=public_tests,
                private_tests=hidden_tests,
                solution_code=solution_code,
                time_limit=time_limit,
                memory_limit=memory_limit,
                stack=stack,
                checker_type=checker_type
            )

            db.add(db_task)
            created_count += 1
            print(f"✅ Задача '{title}' подготовлена к сохранению")

        except Exception as e:
            error_msg = f"Error creating task {task_data.get('title', 'Unknown')}: {str(e)}"
            print(error_msg)
            errors.append(error_msg)
            continue

    try:
        if created_count > 0:
            db.commit()
            print(f"✅ Успешно сохранено {created_count} задач в БД")
            return {
                "status": "success",
                "created_count": created_count,
                "errors": errors if errors else None
            }
        else:
            return {
                "status": "error",
                "created_count": 0,
                "errors": errors
            }
    except Exception as e:
        db.rollback()
        error_msg = f"Error saving tasks to database: {str(e)}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


@router.get("/tasks")
async def get_tasks(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Получить список задач с пагинацией"""
    try:
        tasks = db.query(models.Task).offset(skip).limit(limit).all()

        # Преобразуем задачи в формат, ожидаемый фронтендом
        formatted_tasks = []
        for task in tasks:
            # Безопасно получаем значения, так как поля могли быть добавлены недавно
            try:
                formatted_task = {
                    "id": task.task_id,
                    "title": task.title,
                    "description": task.description or "",
                    "level": task.level or "medium",
                    "category": task.category or "algorithms",
                    "time_limit_seconds": getattr(task, 'time_limit', 1),
                    "memory_limit_mb": getattr(task, 'memory_limit', 64),
                    "checker_type": getattr(task, 'checker_type', 'custom'),
                    "stack": getattr(task, 'stack', ['python']),
                    "visible_tests": task.public_tests or [],
                    "hidden_tests": task.private_tests or [],
                    "solution_code": task.solution_code or ""
                }
                formatted_tasks.append(formatted_task)
            except Exception as e:
                print(f"Error formatting task {task.task_id}: {e}")
                continue

        return {
            "tasks": formatted_tasks,
            "total": db.query(models.Task).count()
        }
    except Exception as e:
        print(f"Error getting tasks: {e}")
        return {"tasks": [], "total": 0}


@router.post("/task")
async def create_single_task(task_data: dict, db: Session = Depends(get_db)):
    """Создать одну задачу (альтернативный эндпоинт)"""
    try:
        print("Создание одной задачи:", json.dumps(task_data, indent=2, ensure_ascii=False))

        # Преобразуем тесты
        public_tests = []
        hidden_tests = []

        # Обрабатываем видимые тесты
        visible_tests = task_data.get('visible_tests', [])
        for i, test in enumerate(visible_tests):
            public_tests.append({
                "id": test.get('id') or f"t{i + 1}",
                "input": test.get('input', ''),
                "expected": test.get('expected', '')
            })

        # Обрабатываем скрытые тесты
        hidden_tests_list = task_data.get('hidden_tests', [])
        for i, test in enumerate(hidden_tests_list):
            hidden_tests.append({
                "id": test.get('id') or f"h{i + 1}",
                "input": test.get('input', ''),
                "expected": test.get('expected', '')
            })

        # Получаем значения
        title = task_data.get('title', 'Без названия')
        level = task_data.get('level', 'medium')
        description = task_data.get('description', '')
        category = task_data.get('category', 'algorithms')
        time_limit = task_data.get('time_limit_seconds', 1)
        memory_limit = task_data.get('memory_limit_mb', 64)
        stack = task_data.get('stack', ['python'])
        checker_type = task_data.get('checker_type', 'custom')
        solution_code = task_data.get('solution_code', '')

        db_task = models.Task(
            title=title,
            level=level,
            description=description,
            category=category,
            public_tests=public_tests,
            private_tests=hidden_tests,
            solution_code=solution_code,
            time_limit=time_limit,
            memory_limit=memory_limit,
            stack=stack,
            checker_type=checker_type
        )

        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        print(f"✅ Задача '{title}' успешно создана с ID: {db_task.task_id}")
        return {
            "status": "success",
            "task_id": db_task.task_id,
            "message": f"Задача '{title}' успешно создана"
        }

    except Exception as e:
        db.rollback()
        error_msg = f"Error creating single task: {str(e)}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


@router.get("/results")
async def get_interview_results(
        skip: int = 0,
        limit: int = 50,
        candidate_name: Optional[str] = None,
        task_title: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        db: Session = Depends(get_db)
):
    """Получить результаты интервью с фильтрацией"""
    try:
        query = db.query(
            models.Interview,
            models.User,
            models.Task
        ).join(
            models.User, models.Interview.user_id == models.User.id
        ).join(
            models.Task, models.Interview.task_id == models.Task.task_id
        )

        # Применяем фильтры
        if candidate_name:
            query = query.filter(models.User.name.ilike(f"%{candidate_name}%"))

        if task_title:
            query = query.filter(models.Task.title.ilike(f"%{task_title}%"))

        if date_from:
            query = query.filter(models.Interview.created_at >= date_from)

        if date_to:
            query = query.filter(models.Interview.created_at <= date_to)

        total = query.count()
        results = query.offset(skip).limit(limit).all()

        # Форматируем ответ
        formatted_results = []
        for interview, user, task in results:
            formatted_results.append({
                "interview_id": interview.interview_id,
                "candidate_name": user.name,
                "candidate_email": user.email,
                "task_title": task.title,
                "task_level": task.level,
                "start_time": interview.start_time.isoformat() if interview.start_time else None,
                "end_time": interview.end_time.isoformat() if interview.end_time else None,
                "duration": interview.duration,
                "tries": interview.tries,
                "final_result": interview.final_result,
                "code_quality_score": interview.code_quality_metrics.get("style_score",
                                                                         0) if interview.code_quality_metrics else 0,
                "soft_skills_score": interview.soft_skills_score,
                "ai_feedback": interview.ai_feedback
            })

        return {
            "results": formatted_results,
            "total": total,
            "page": skip // limit + 1,
            "pages": (total + limit - 1) // limit
        }
    except Exception as e:
        print(f"Error getting interview results: {e}")
        return {"results": [], "total": 0, "page": 1, "pages": 0}


@router.get("/debug/tasks")
async def debug_tasks(db: Session = Depends(get_db)):
    """Простой эндпоинт для отладки - показывает все задачи"""
    try:
        tasks = db.query(models.Task).all()
        return {
            "total_tasks": len(tasks),
            "tasks": [
                {
                    "id": t.task_id,
                    "title": t.title,
                    "level": t.level,
                    "category": t.category,
                    "time_limit": getattr(t, 'time_limit', 'N/A'),
                    "memory_limit": getattr(t, 'memory_limit', 'N/A'),
                    "checker_type": getattr(t, 'checker_type', 'N/A'),
                    "stack": getattr(t, 'stack', 'N/A'),
                    "visible_tests_count": len(t.public_tests) if t.public_tests else 0,
                    "hidden_tests_count": len(t.private_tests) if t.private_tests else 0,
                    "public_tests": t.public_tests,
                    "private_tests": t.private_tests
                }
                for t in tasks
            ]
        }
    except Exception as e:
        print(f"Error in debug_tasks: {e}")
        return {"total_tasks": 0, "tasks": []}


@router.get("/debug/schema")
async def debug_schema():
    """Показать ожидаемую схему данных"""
    return {
        "expected_schema": {
            "id": "string (optional)",
            "title": "string",
            "description": "string (optional)",
            "level": "string (optional)",
            "category": "string (optional)",
            "time_limit_seconds": "number (optional)",
            "memory_limit_mb": "number (optional)",
            "checker_type": "string (optional)",
            "stack": "array of strings (optional)",
            "visible_tests": [
                {
                    "id": "string (optional)",
                    "input": "string",
                    "expected": "string"
                }
            ],
            "hidden_tests": [
                {
                    "id": "string (optional)",
                    "input": "string",
                    "expected": "string"
                }
            ],
            "solution_code": "string (optional)"
        },
        "note": "Для тестирования используйте эндпоинт POST /api/admin/task для одной задачи"
    }


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Удалить задачу по ID"""
    try:
        task = db.query(models.Task).filter(models.Task.task_id == task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        db.delete(task)
        db.commit()

        return {"status": "success", "message": f"Task {task_id} deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting task: {str(e)}")


@router.get("/health")
async def health_check():
    """Проверка работоспособности админ API"""
    return {"status": "ok", "message": "Admin API is working"}