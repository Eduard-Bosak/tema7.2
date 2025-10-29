"""
Модуль конфигурации приложения.
Содержит все настройки, загружаемые из переменных окружения.
"""
import os
from dotenv import load_dotenv

# Загрузка переменных окружения из файла .env
load_dotenv()

# Настройки базы данных
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mydb.db")

# Настройки Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Настройки Celery
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# Настройки Email
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.yandex.ru")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

# Настройки кеширования (время в секундах)
CACHE_EXPIRE_PRODUCTS_LIST = int(os.getenv("CACHE_EXPIRE_PRODUCTS_LIST", "120"))
CACHE_EXPIRE_PRODUCT_DETAIL = int(os.getenv("CACHE_EXPIRE_PRODUCT_DETAIL", "60"))
CACHE_EXPIRE_SUPPLIERS_LIST = int(os.getenv("CACHE_EXPIRE_SUPPLIERS_LIST", "120"))
CACHE_EXPIRE_SUPPLIER_DETAIL = int(os.getenv("CACHE_EXPIRE_SUPPLIER_DETAIL", "60"))
CACHE_EXPIRE_SALES = int(os.getenv("CACHE_EXPIRE_SALES", "60"))
CACHE_EXPIRE_SHIPMENTS = int(os.getenv("CACHE_EXPIRE_SHIPMENTS", "60"))
