"""
Модуль с моделями базы данных.
Определяет структуру таблиц для продуктов, поставщиков, продаж и отгрузок.
"""
from datetime import datetime, UTC

from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql.sqltypes import DateTime

from datebase import Base


class Supplier(Base):
    """
    Модель поставщика.
    Содержит информацию о поставщиках товаров.
    """
    __tablename__ = 'suppliers'
    
    id = Column(Integer, primary_key=True, index=True, comment="Уникальный идентификатор поставщика")
    name = Column(String(100), nullable=False, unique=True, comment="Название поставщика")
    contact_info = Column(String(250), comment="Контактная информация")
    
    # Отношения с другими таблицами
    products = relationship("Product", back_populates="supplier", cascade="all, delete-orphan")
    shipments = relationship("Shipment", back_populates="supplier", cascade="all, delete-orphan")


class Product(Base):
    """
    Модель товара.
    Хранит информацию о товарах и связи с поставщиками.
    """
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True, index=True, comment="Уникальный идентификатор товара")
    name = Column(String(100), nullable=False, comment="Название товара")
    supplier_id = Column(Integer, ForeignKey('suppliers.id'), nullable=False, comment="ID поставщика")
    price = Column(Float, nullable=False, comment="Цена товара")
    
    # Отношения с другими таблицами
    supplier = relationship("Supplier", back_populates="products")
    sales = relationship("Sale", back_populates="product", cascade="all, delete-orphan")


class Sale(Base):
    """
    Модель продажи.
    Фиксирует факт продажи товара с указанием количества и даты.
    """
    __tablename__ = 'sales'
    
    id = Column(Integer, primary_key=True, index=True, comment="Уникальный идентификатор продажи")
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, comment="ID проданного товара")
    quantity = Column(Integer, default=1, comment="Количество проданного товара")
    sale_date = Column(DateTime, default=lambda: datetime.now(UTC), comment="Дата и время продажи")
    
    # Отношения с другими таблицами
    product = relationship("Product", back_populates="sales")


class Shipment(Base):
    """
    Модель отгрузки.
    Фиксирует факт отгрузки товара от поставщика.
    """
    __tablename__ = 'shipments'
    
    id = Column(Integer, primary_key=True, index=True, comment="Уникальный идентификатор отгрузки")
    supplier_id = Column(Integer, ForeignKey('suppliers.id'), nullable=False, comment="ID поставщика")
    shipped_at = Column(DateTime, default=lambda: datetime.now(UTC), comment="Дата и время отгрузки")
    
    # Отношения с другими таблицами
    supplier = relationship("Supplier", back_populates="shipments")