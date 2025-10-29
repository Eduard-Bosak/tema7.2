"""
Главный модуль FastAPI приложения.
Инициализирует приложение, настраивает кеширование Redis и регистрирует роутеры.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from redis import asyncio as aioredis

from datebase import create_tables
from routes import router
from config import REDIS_URL


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Менеджер жизненного цикла приложения.
    Выполняет инициализацию при запуске и очистку при остановке.
    
    Args:
        app: Экземпляр FastAPI приложения
    """
    # Инициализация при запуске приложения
    print("🚀 Запуск приложения...")
    
    # Инициализация Redis для кеширования
    try:
        redis = await aioredis.from_url(
            REDIS_URL,
            encoding='utf8',
            decode_responses=False  # ВАЖНО: должно быть False для fastapi-cache2
        )
        FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")
        print("✓ Redis кеш успешно инициализирован")
    except Exception as e:
        print(f"✗ Ошибка подключения к Redis: {e}")
        print("  Убедитесь, что Redis сервер запущен на localhost:6379")
    
    # Создание таблиц в базе данных
    try:
        create_tables()
        print("✓ Таблицы базы данных созданы/проверены")
    except Exception as e:
        print(f"✗ Ошибка создания таблиц: {e}")
    
    print("✓ Приложение готово к работе\n")
    
    yield  # Приложение работает
    
    # Очистка при остановке приложения
    print("\n🛑 Остановка приложения...")


# Создание экземпляра FastAPI приложения
app = FastAPI(
    title="API системы учёта товаров и поставщиков",
    description=(
        "API для работы с товарами, поставщиками, продажами и отгрузками.\n\n"
        "Функционал:\n"
        "- Кеширование всех GET запросов с использованием Redis\n"
        "- Фоновая отправка статистики по email через Celery\n"
        "- Полная работа с базой данных через SQLAlchemy"
    ),
    version="1.0.0",
    lifespan=lifespan
)

# Подключение роутеров с API эндпоинтами
app.include_router(router, tags=["API"])


# Корневой эндпоинт для проверки работы сервера
@app.get(
    "/",
    summary="Главная страница",
    description="Возвращает информацию о статусе API"
)
async def root():
    """
    Корневой эндпоинт для проверки работоспособности API.
    
    Returns:
        dict: Информация о статусе и доступных эндпоинтах
    """
    return {
        "status": "running",
        "message": "API системы учёта товаров и поставщиков работает",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# Обработчик глобальных ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Глобальный обработчик необработанных исключений.
    
    Args:
        request: HTTP запрос
        exc: Исключение
    
    Returns:
        JSONResponse: Ответ с информацией об ошибке
    """
    print(f"Необработанная ошибка: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Внутренняя ошибка сервера",
            "message": str(exc)
        }
    )


# Запуск сервера (только для разработки)
if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("ВНИМАНИЕ: Для работы приложения необходимо:")
    print("1. Запущенный Redis сервер (redis-server)")
    print("2. Запущенный Celery worker:")
    print("   celery -A tasks worker --loglevel=info --pool=solo")
    print("3. Настроенные переменные окружения в файле .env")
    print("=" * 60)
    print()
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )