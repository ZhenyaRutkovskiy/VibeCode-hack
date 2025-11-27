# check_db.py
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from sqlalchemy import text


def check_tasks_structure():
    with engine.connect() as conn:
        # Используем text() для SQL выражений
        result = conn.execute(text("PRAGMA table_info(tasks)"))
        columns = result.fetchall()

        print("📋 Структура таблицы tasks:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")


if __name__ == "__main__":
    check_tasks_structure()