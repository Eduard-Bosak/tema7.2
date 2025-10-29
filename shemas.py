"""
Модуль с Pydantic схемами для валидации данных.
Определяет структуру данных для API запросов и ответов.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SupplierBase(BaseModel):
    """Базовая схема поставщика"""
    name: str = Field(..., description="Название поставщика", min_length=1, max_length=100)


class SupplierCreate(SupplierBase):
    """Схема для создания поставщика"""
    contact_info: Optional[str] = Field(None, description="Контактная информация", max_length=250)


class SupplierOut(SupplierBase):
    """Схема для вывода информации о поставщике"""
    id: int = Field(..., description="Уникальный идентификатор")
    contact_info: Optional[str] = None

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    """Базовая схема товара"""
    name: str = Field(..., description="Название товара", min_length=1, max_length=100)
    price: float = Field(..., description="Цена товара", gt=0)


class ProductCreate(ProductBase):
    """Схема для создания товара"""
    supplier_id: int = Field(..., description="ID поставщика", gt=0)


class ProductOut(ProductBase):
    """Схема для вывода информации о товаре"""
    id: int = Field(..., description="Уникальный идентификатор")
    supplier_id: int = Field(..., description="ID поставщика")

    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    """Базовая схема продажи"""
    product_id: int = Field(..., description="ID товара", gt=0)
    quantity: int = Field(..., description="Количество", gt=0)


class SaleCreate(SaleBase):
    """Схема для создания продажи"""
    pass


class SaleOut(SaleBase):
    """Схема для вывода информации о продаже"""
    id: int = Field(..., description="Уникальный идентификатор")
    sale_date: datetime = Field(..., description="Дата и время продажи")

    class Config:
        from_attributes = True


class ShipmentBase(BaseModel):
    """Базовая схема отгрузки"""
    supplier_id: int = Field(..., description="ID поставщика", gt=0)


class ShipmentCreate(ShipmentBase):
    """Схема для создания отгрузки"""
    shipped_at: Optional[datetime] = Field(None, description="Дата и время отгрузки")


class ShipmentOut(ShipmentBase):
    """Схема для вывода информации об отгрузке"""
    id: int = Field(..., description="Уникальный идентификатор")
    shipped_at: datetime = Field(..., description="Дата и время отгрузки")

    class Config:
        from_attributes = True


class StatisticsRequest(BaseModel):
    """Схема запроса на отправку статистики"""
    supplier_id: int = Field(..., description="ID поставщика", gt=0)
    email: str = Field(..., description="Email для отправки отчета", pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')