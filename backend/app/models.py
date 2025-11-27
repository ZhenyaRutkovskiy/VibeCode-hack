from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    level = Column(String)
    resume_text = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    interviews = relationship("Interview", back_populates="user")


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    level = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String)

    # Добавляем недостающие поля с значениями по умолчанию
    time_limit = Column(Integer, default=1)  # время в секундах
    memory_limit = Column(Integer, default=64)  # память в MB
    checker_type = Column(String, default="custom")
    stack = Column(JSON, default=lambda: ["python"])  # поддерживаемые языки

    public_tests = Column(JSON)
    private_tests = Column(JSON)
    solution_code = Column(Text)
    created_by = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())

    interviews = relationship("Interview", back_populates="task")


class Interview(Base):
    __tablename__ = "interviews"

    interview_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.task_id"))
    start_time = Column(DateTime, server_default=func.now())
    end_time = Column(DateTime)
    duration = Column(Integer)
    code_submission = Column(Text)
    tries = Column(Integer, default=0)
    code_quality_metrics = Column(JSON)
    soft_skills_score = Column(Integer)
    final_result = Column(String)
    ai_feedback = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="interviews")
    task = relationship("Task", back_populates="interviews")
    chat_messages = relationship("ChatMessage", back_populates="interview")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    message_id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.interview_id"), nullable=False)
    is_from_user = Column(Boolean, nullable=False)
    message_text = Column(Text, nullable=False)
    sent_at = Column(DateTime, server_default=func.now())

    interview = relationship("Interview", back_populates="chat_messages")