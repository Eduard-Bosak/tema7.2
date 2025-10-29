"""
Модуль с маршрутами API.
Содержит все эндпоинты для работы с товарами, поставщиками, продажами и отгрузками.
Все методы GET кешируются с использованием Redis.
"""
from typing import List
from fastapi import APIRouter, Depends, Request, Response, HTTPException, status
from sqlalchemy.orm import Session
from fastapi_cache.decorator import cache

from datebase import get_db
from models import Product, Supplier, Sale, Shipment
from shemas import ProductOut, SupplierOut, SaleOut, ShipmentOut, StatisticsRequest
from tasks import send_statistics_report
from config import (
    CACHE_EXPIRE_PRODUCTS_LIST,
    CACHE_EXPIRE_PRODUCT_DETAIL,
    CACHE_EXPIRE_SUPPLIERS_LIST,
    CACHE_EXPIRE_SUPPLIER_DETAIL,
    CACHE_EXPIRE_SALES,
    CACHE_EXPIRE_SHIPMENTS
)

router = APIRouter()


# ========== ЭНДПОИНТЫ ДЛЯ РАБОТЫ С ТОВАРАМИ ==========

@router.get(
    "/products/",
    response_model=List[ProductOut],
    summary="Получить список всех товаров",
    description="Возвращает список всех товаров с кешированием на 120 секунд"
)
@cache(expire=CACHE_EXPIRE_PRODUCTS_LIST)
async def get_products(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение списка всех товаров из базы данных.
    
    Args:
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        List[ProductOut]: Список товаров
    """
    products = db.query(Product).all()
    return products


@router.get(
    "/products/{name}",
    response_model=ProductOut,
    summary="Получить товар по названию",
    description="Возвращает информацию о товаре с указанным названием"
)
@cache(expire=CACHE_EXPIRE_PRODUCT_DETAIL)
async def get_product(
    name: str,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение информации о конкретном товаре по его названию.
    
    Args:
        name: Название товара
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        ProductOut: Информация о товаре
    
    Raises:
        HTTPException: Если товар не найден (404)
    """
    product = db.query(Product).filter(Product.name == name).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Товар с названием '{name}' не найден"
        )
    return product


# ========== ЭНДПОИНТЫ ДЛЯ РАБОТЫ С ПОСТАВЩИКАМИ ==========

@router.get(
    "/suppliers/",
    response_model=List[SupplierOut],
    summary="Получить список всех поставщиков",
    description="Возвращает список всех поставщиков с кешированием на 120 секунд"
)
@cache(expire=CACHE_EXPIRE_SUPPLIERS_LIST)
async def get_suppliers(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение списка всех поставщиков из базы данных.
    
    Args:
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        List[SupplierOut]: Список поставщиков
    """
    suppliers = db.query(Supplier).all()
    return suppliers


@router.get(
    "/suppliers/{id}",
    response_model=SupplierOut,
    summary="Получить поставщика по ID",
    description="Возвращает информацию о поставщике с указанным ID"
)
@cache(expire=CACHE_EXPIRE_SUPPLIER_DETAIL)
async def get_supplier(
    id: int,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение информации о конкретном поставщике по его ID.
    
    Args:
        id: Идентификатор поставщика
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        SupplierOut: Информация о поставщике
    
    Raises:
        HTTPException: Если поставщик не найден (404)
    """
    supplier = db.query(Supplier).filter(Supplier.id == id).first()
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Поставщик с ID {id} не найден"
        )
    return supplier


# ========== ЭНДПОИНТЫ ДЛЯ РАБОТЫ С ПРОДАЖАМИ ==========

@router.get(
    "/sales/{sale_date}",
    response_model=List[SaleOut],
    summary="Получить продажи по дате",
    description="Возвращает список всех продаж за указанную дату"
)
@cache(expire=CACHE_EXPIRE_SALES)
async def get_sales(
    sale_date: str,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение списка продаж за определенную дату.
    
    Args:
        sale_date: Дата в формате YYYY-MM-DD
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        List[SaleOut]: Список продаж
    
    Raises:
        HTTPException: Если продажи не найдены (404)
    """
    sales = db.query(Sale).filter(Sale.sale_date == sale_date).all()
    if not sales:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Продажи за дату {sale_date} не найдены"
        )
    return sales


# ========== ЭНДПОИНТЫ ДЛЯ РАБОТЫ С ОТГРУЗКАМИ ==========

@router.get(
    "/shipments/{supplier_id}",
    response_model=List[ShipmentOut],
    summary="Получить отгрузки поставщика",
    description="Возвращает список всех отгрузок указанного поставщика"
)
@cache(expire=CACHE_EXPIRE_SHIPMENTS)
async def get_shipments(
    supplier_id: int,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Получение списка отгрузок конкретного поставщика.
    
    Args:
        supplier_id: Идентификатор поставщика
        request: HTTP запрос (необходим для кеширования)
        response: HTTP ответ (необходим для кеширования)
        db: Сессия базы данных
    
    Returns:
        List[ShipmentOut]: Список отгрузок
    
    Raises:
        HTTPException: Если отгрузки не найдены (404)
    """
    shipments = db.query(Shipment).filter(Shipment.supplier_id == supplier_id).all()
    if not shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Отгрузки для поставщика с ID {supplier_id} не найдены"
        )
    return shipments


# ========== ЭНДПОИНТ ДЛЯ ОТПРАВКИ СТАТИСТИКИ ==========

@router.post(
    "/statistics/",
    summary="Отправить статистику на email",
    description="Ставит в очередь фоновую задачу на отправку статистики по поставщику на указанный email",
    status_code=status.HTTP_202_ACCEPTED
)
async def send_statistics(
    data: StatisticsRequest,
    db: Session = Depends(get_db)
):
    """
    Постановка в очередь задачи на отправку статистики по поставщику.
    
    Выполняет проверку существования поставщика перед постановкой задачи.
    Фактическая отправка происходит асинхронно через Celery.
    
    Args:
        data: Данные запроса (ID поставщика и email)
        db: Сессия базы данных
    
    Returns:
        dict: Сообщение о статусе постановки задачи
    
    Raises:
        HTTPException: Если поставщик не найден (404)
    """
    # Проверяем существование поставщика перед постановкой задачи
    supplier = db.query(Supplier).filter(Supplier.id == data.supplier_id).first()
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Поставщик с ID {data.supplier_id} не найден"
        )
    
    # Ставим задачу в очередь Celery
    send_statistics_report.delay(data.supplier_id, data.email)
    
    return {
        "message": "Отчёт будет отправлен на почту в ближайшее время",
        "supplier_id": data.supplier_id,
        "email": data.email
    }
