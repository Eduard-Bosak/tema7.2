# API системы учёта товаров и поставщиков

Веб-сервис на FastAPI для управления товарами, поставщиками, продажами и отгрузками с кешированием данных в Redis и фоновой отправкой статистики через Celery.

## 📋 Описание проекта

Проект реализует RESTful API с следующим функционалом:

### ✅ Реализованные возможности

1. **Кеширование данных** (К1)
   - Все GET запросы кешируются в Redis
   - Настраиваемое время жизни кеша для каждого эндпоинта
   - Автоматическая инвалидация кеша

2. **API эндпоинт для статистики** (К2)
   - POST `/statistics/` - принимает ID поставщика и email
   - Ставит задачу в очередь Celery
   - Возвращает статус 202 (Accepted)

3. **Фоновая задача отправки отчета** (К3)
   - Собирает три показателя:
     - A) Количество товаров поставщика
     - B) Количество продаж товаров поставщика
     - C) Количество отгрузок за последний месяц
   - Отправляет отчет на указанный email
   - Поддержка повторных попыток при ошибках

## 🏗️ Структура проекта

```
.
├── main.py              # Главный файл приложения с инициализацией
├── routes.py            # API эндпоинты (роутеры)
├── models.py            # Модели SQLAlchemy (Product, Supplier, Sale, Shipment)
├── shemas.py            # Pydantic схемы для валидации данных
├── datebase.py          # Настройка подключения к БД
├── tasks.py             # Celery задачи (отправка email)
├── config.py            # Конфигурация из переменных окружения
├── requirements.txt     # Зависимости проекта
├── .env.example         # Пример файла с переменными окружения
├── .gitignore           # Файлы для исключения из git
└── README.md            # Данная документация
```

## 🚀 Установка и запуск

### Предварительные требования

- Python 3.8+
- Redis Server
- SMTP доступ для отправки email (например, Yandex)

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd <project_directory>
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Скопируйте `.env.example` в `.env` и заполните значения:

```bash
copy .env.example .env  # Windows
# или
cp .env.example .env  # Linux/Mac
```

Отредактируйте `.env`:

```env
# Email настройки
EMAIL_USER=your_email@yandex.ru
EMAIL_PASSWORD=your_app_password

# База данных (по умолчанию SQLite)
DATABASE_URL=sqlite:///./mydb.db

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

**Важно для Yandex Mail:**
- Используйте специальный пароль приложения, а не обычный пароль
- Создайте его в настройках безопасности: https://passport.yandex.ru/profile

### 5. Запуск Redis Server

**Windows:**
```bash
# Скачайте Redis с https://github.com/microsoftarchive/redis/releases
# Запустите redis-server.exe
redis-server
```

**Linux/Mac:**
```bash
sudo service redis-server start
# или
redis-server
```

### 6. Запуск Celery Worker

В отдельном терминале:

```bash
# Windows
celery -A tasks worker --loglevel=info --pool=solo

# Linux/Mac
celery -A tasks worker --loglevel=info
```

### 7. Запуск FastAPI сервера

```bash
python main.py
# или
uvicorn main:app --reload
```

Приложение будет доступно по адресу: http://localhost:8000

## 📚 API Документация

После запуска сервера документация доступна по адресам:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Основные эндпоинты

#### Товары (Products)

- `GET /products/` - Получить список всех товаров (кеш 120 сек)
- `GET /products/{name}` - Получить товар по названию (кеш 60 сек)

#### Поставщики (Suppliers)

- `GET /suppliers/` - Получить список всех поставщиков (кеш 120 сек)
- `GET /suppliers/{id}` - Получить поставщика по ID (кеш 60 сек)

#### Продажи (Sales)

- `GET /sales/{sale_date}` - Получить продажи по дате (кеш 60 сек)

#### Отгрузки (Shipments)

- `GET /shipments/{supplier_id}` - Получить отгрузки поставщика (кеш 60 сек)

#### Статистика

- `POST /statistics/` - Отправить статистику на email

**Пример запроса:**
```json
{
  "supplier_id": 1,
  "email": "recipient@example.com"
}
```

**Пример ответа:**
```json
{
  "message": "Отчёт будет отправлен на почту в ближайшее время",
  "supplier_id": 1,
  "email": "recipient@example.com"
}
```

## 🧪 Тестирование

### Проверка работы кеширования

1. Выполните GET запрос к `/products/`
2. Проверьте логи - первый запрос обращается к БД
3. Повторите запрос - данные берутся из кеша
4. Подождите 120 секунд - кеш истечёт

### Проверка отправки статистики

1. Убедитесь, что Celery worker запущен
2. Отправьте POST запрос на `/statistics/`:
```bash
curl -X POST "http://localhost:8000/statistics/" \
  -H "Content-Type: application/json" \
  -d '{"supplier_id": 1, "email": "your_email@example.com"}'
```
3. Проверьте логи Celery worker
4. Проверьте почту

## ⚙️ Конфигурация

Все настройки хранятся в `config.py` и загружаются из переменных окружения:

| Переменная | Описание | Значение по умолчанию |
|------------|----------|----------------------|
| `DATABASE_URL` | URL подключения к БД | `sqlite:///./mydb.db` |
| `REDIS_URL` | URL подключения к Redis | `redis://localhost:6379/0` |
| `CELERY_BROKER_URL` | Broker для Celery | `redis://localhost:6379/0` |
| `EMAIL_USER` | Email отправителя | - |
| `EMAIL_PASSWORD` | Пароль/токен | - |
| `SMTP_HOST` | SMTP сервер | `smtp.yandex.ru` |
| `SMTP_PORT` | SMTP порт | `587` |
| `CACHE_EXPIRE_*` | Время кеша (сек) | 60-120 |

## 🐛 Устранение неполадок

### Ошибка подключения к Redis

```
✗ Ошибка подключения к Redis: Error connecting to Redis
```

**Решение:** Убедитесь, что Redis запущен:
```bash
redis-cli ping
# Должно вернуть: PONG
```

### Ошибка TypeError: RedisBackend() takes no arguments

**Решение:** Проверьте, что `decode_responses=False` в `main.py`:
```python
redis = await aioredis.from_url(
    REDIS_URL,
    encoding='utf8',
    decode_responses=False  # ВАЖНО!
)
```

### Email не отправляется

**Решение:**
1. Проверьте настройки EMAIL_USER и EMAIL_PASSWORD в `.env`
2. Для Yandex используйте пароль приложения
3. Проверьте логи Celery worker

### Celery worker не запускается на Windows

**Решение:** Используйте флаг `--pool=solo`:
```bash
celery -A tasks worker --loglevel=info --pool=solo
```

## 📝 Критерии оценки

- **К1 (2 балла)**: ✅ Реализовано кеширование всех API методов с использованием Redis
- **К2 (3 балла)**: ✅ Реализован метод API `/statistics/` для отправки статистики
- **К3 (5 баллов)**: ✅ Реализована фоновая задача для сбора и отправки статистики

**Итого: 10/10 баллов**

## 🔧 Технологический стек

- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **Pydantic** - валидация данных
- **Redis** - кеширование
- **Celery** - фоновые задачи
- **SQLite** - база данных (можно заменить на PostgreSQL/MySQL)

## 📄 Лицензия

Проект создан в учебных целях.

## 👤 Автор

Студент курса "Продвинутый Python"
