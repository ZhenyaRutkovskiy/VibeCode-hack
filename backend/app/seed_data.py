# backend/app/seed_data.py
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from . import models


def seed_database():
    # Создаем таблицы если их нет
    models.Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Проверяем, есть ли уже задачи
        task_count = db.query(models.Task).count()

        if task_count == 0:
            print("🔄 Заполняем базу данных тестовыми задачами...")

            # Добавляем тестовые задачи
            tasks = [
                models.Task(
                    title="Удвоить число",
                    level="easy",
                    description="Реализуйте функцию solution(x), возвращающую x * 2",
                    category="algorithms",
                    public_tests=[
                        {"id": "t1", "input": "2", "expected": "4"},
                        {"id": "t2", "input": "5", "expected": "10"}
                    ],
                    private_tests=[
                        {"id": "h1", "input": "100", "expected": "200"},
                        {"id": "h2", "input": "0", "expected": "0"}
                    ],
                    solution_code="def solution(x):\n    return x * 2"
                ),
                models.Task(
                    title="Сумма чисел",
                    level="easy",
                    description="Реализуйте функцию sum(a, b), возвращающую сумму двух чисел",
                    category="algorithms",
                    public_tests=[
                        {"id": "t1", "input": "1, 2", "expected": "3"},
                        {"id": "t2", "input": "5, -3", "expected": "2"}
                    ],
                    private_tests=[
                        {"id": "h1", "input": "0, 0", "expected": "0"},
                        {"id": "h2", "input": "-5, -3", "expected": "-8"}
                    ],
                    solution_code="def sum(a, b):\n    return a + b"
                )
            ]

            for task in tasks:
                db.add(task)

            db.commit()
            print("✅ База данных заполнена тестовыми задачами!")

        else:
            print(f"✅ В базе уже есть {task_count} задач")

    except Exception as e:
        print(f"❌ Ошибка при заполнении БД: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()