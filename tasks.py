"""
Модуль с фоновыми задачами Celery.
Содержит задачи для асинхронной отправки отчетов по email.
"""
import smtplib
from datetime import datetime, timedelta, UTC
from email.mime.text import MIMEText
from typing import Optional

from celery import Celery
from sqlalchemy.orm import Session

from datebase import SessionLocal
from models import Supplier, Product, Sale, Shipment
from config import (
    CELERY_BROKER_URL,
    CELERY_RESULT_BACKEND,
    EMAIL_USER,
    EMAIL_PASSWORD,
    SMTP_HOST,
    SMTP_PORT
)

# Инициализация Celery приложения
celery_app = Celery(
    'tasks',
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    broker_connection_retry_on_startup=True
)

# Настройки Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


def send_email(to_email: str, subject: str, body: str) -> bool:
    """
    Отправка email через SMTP сервер.
    
    Args:
        to_email: Email получателя
        subject: Тема письма
        body: Текст письма
    
    Returns:
        bool: True если отправка успешна, False в случае ошибки
    
    Raises:
        ValueError: Если не настроены учетные данные email
    """
    if not EMAIL_USER or not EMAIL_PASSWORD:
        raise ValueError(
            "Не настроены учетные данные для отправки email. "
            "Проверьте переменные окружения EMAIL_USER и EMAIL_PASSWORD"
        )
    
    try:
        # Формирование MIME сообщения
        msg = MIMEText(body, 'plain', 'utf-8')
        msg['Subject'] = subject
        msg['From'] = EMAIL_USER
        msg['To'] = to_email
        
        # Подключение к SMTP серверу и отправка
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()  # Включение шифрования TLS
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.send_message(msg)
        
        return True
    
    except smtplib.SMTPAuthenticationError:
        print(f"Ошибка аутентификации при отправке на {to_email}")
        return False
    except smtplib.SMTPException as e:
        print(f"Ошибка SMTP при отправке на {to_email}: {str(e)}")
        return False
    except Exception as e:
        print(f"Неожиданная ошибка при отправке на {to_email}: {str(e)}")
        return False


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_statistics_report(self, supplier_id: int, email: str) -> str:
    """
    Фоновая задача для сбора и отправки статистики по поставщику.
    
    Собирает три показателя:
    A) Количество товаров поставщика
    B) Количество продаж товаров поставщика
    C) Количество отгрузок за последний месяц
    
    Args:
        self: Контекст задачи Celery (bind=True)
        supplier_id: Идентификатор поставщика
        email: Email для отправки отчета
    
    Returns:
        str: Статус выполнения задачи
    
    Raises:
        Exception: В случае критических ошибок (будет повторная попытка)
    """
    db: Optional[Session] = None
    
    try:
        # Создание сессии БД
        db = SessionLocal()
        
        # Поиск поставщика в базе данных
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            return f"Поставщик с ID {supplier_id} не найден"
        
        # A) Подсчет количества товаров поставщика
        product_count = db.query(Product).filter(
            Product.supplier_id == supplier_id
        ).count()
        
        # B) Подсчет количества продаж товаров поставщика
        sales_count = db.query(Sale).join(Product).filter(
            Product.supplier_id == supplier_id
        ).count()
        
        # C) Подсчет количества отгрузок за последний месяц
        one_month_ago = datetime.now(UTC) - timedelta(days=30)
        shipment_count = db.query(Shipment).filter(
            Shipment.supplier_id == supplier_id,
            Shipment.shipped_at >= one_month_ago
        ).count()
        
        # Формирование текста отчета
        body = (
            f"Отчёт по поставщику: {supplier.name}\n"
            f"{'=' * 50}\n\n"
            f"A) Количество товаров у продавца: {product_count}\n"
            f"B) Количество продаж товаров поставщика: {sales_count}\n"
            f"C) Количество отгрузок за последний месяц: {shipment_count}\n\n"
            f"Отчёт сформирован: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
        )
        
        # Отправка email
        success = send_email(
            to_email=email,
            subject=f"Статистика поставщика {supplier.name}",
            body=body
        )
        
        if success:
            return f"Отчёт для поставщика {supplier.name} успешно отправлен на {email}"
        else:
            # Повторная попытка в случае неудачи
            raise self.retry(exc=Exception("Не удалось отправить email"))
    
    except Exception as exc:
        # Логирование ошибки и повторная попытка
        print(f"Ошибка при формировании отчёта: {str(exc)}")
        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc)
        return f"Не удалось отправить отчёт после {self.max_retries} попыток: {str(exc)}"
    
    finally:
        # Закрытие сессии БД в любом случае
        if db:
            db.close()