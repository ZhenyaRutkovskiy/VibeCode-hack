# reset_db.py
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base
from app import models


def reset_database():
    print("🗑️ Удаляем старые таблицы...")
    Base.metadata.drop_all(bind=engine)

    print("🔄 Создаем новые таблицы...")
    Base.metadata.create_all(bind=engine)

    print("✅ База данных пересоздана с новой структурой!")
    print("📊 Созданы таблицы:")
    for table in Base.metadata.tables:
        print(f"   - {table}")


if __name__ == "__main__":
    reset_database()