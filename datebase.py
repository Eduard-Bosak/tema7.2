"""
Модуль для работы с базой данных.
Содержит настройки подключения к SQLite и функции для управления сессиями.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL

# Создание движка базы данных
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Необходимо для SQLite
)

# Фабрика сессий для работы с БД
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# Базовый класс для всех моделей
Base = declarative_base()


def create_tables():
    """
    Создает все таблицы в базе данных на основе определенных моделей.
    Вызывается при старте приложения.
    """
    Base.metadata.create_all(bind=engine)


def get_db():
    """
    Генератор для получения сессии базы данных.
    Используется как зависимость в FastAPI эндпоинтах.
    
    Yields:
        Session: Сессия для работы с базой данных
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()