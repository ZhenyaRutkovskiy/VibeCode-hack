# recreate_db.py в папке backend/
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base
from app import models


def recreate_database():
    print("🗑️ Удаляем старую БД...")
    # Полностью удаляем все таблицы
    Base.metadata.drop_all(bind=engine)

    print("🔄 Создаем новые таблицы...")
    # Создаем заново
    Base.metadata.create_all(bind=engine)

    # Проверяем структуру
    from sqlalchemy import text
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info(tasks)"))
        columns = result.fetchall()

        print("📋 Структура таблицы tasks:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")

    print("✅ База данных полностью пересоздана!")


if __name__ == "__main__":
    recreate_database()