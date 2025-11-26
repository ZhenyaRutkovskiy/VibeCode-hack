from .database import engine, SessionLocal
from . import models


def init_db():
    # Создаем таблицы
    models.Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Проверяем, есть ли уже задачи
        existing_task = db.query(models.Task).first()
        if not existing_task:
            # Добавляем тестовые задачи
            test_task = models.Task(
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
            )
            db.add(test_task)

            # Еще одна задача
            another_task = models.Task(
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
            db.add(another_task)

            db.commit()
            print("✅ База данных инициализирована с тестовыми данными!")
        else:
            print("✅ База данных уже существует")

    except Exception as e:
        print(f"❌ Ошибка при инициализации БД: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
