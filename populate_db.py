"""
Скрипт для заполнения базы данных тестовыми данными.
Создает примеры поставщиков, товаров, продаж и отгрузок.
"""
from datetime import datetime, timedelta, UTC
from datebase import SessionLocal, create_tables
from models import Supplier, Product, Sale, Shipment


def populate_database():
    """
    Заполняет базу данных тестовыми данными.
    """
    # Создание таблиц, если их нет
    create_tables()
    
    # Создание сессии
    db = SessionLocal()
    
    try:
        print("Начало заполнения базы данных тестовыми данными...\n")
        
        # Проверка, есть ли уже данные
        if db.query(Supplier).count() > 0:
            print("⚠ База данных уже содержит данные.")
            response = input("Очистить и заполнить заново? (yes/no): ")
            if response.lower() != 'yes':
                print("Операция отменена.")
                return
            
            # Очистка таблиц
            db.query(Sale).delete()
            db.query(Shipment).delete()
            db.query(Product).delete()
            db.query(Supplier).delete()
            db.commit()
            print("✓ База данных очищена\n")
        
        # Создание поставщиков
        suppliers = [
            Supplier(
                name="ООО Электроника Плюс",
                contact_info="info@electronika.ru, +7 (495) 123-45-67"
            ),
            Supplier(
                name="ИП Мебельный Мир",
                contact_info="sales@mebel-mir.ru, +7 (812) 987-65-43"
            ),
            Supplier(
                name="АО Продукты Свежие",
                contact_info="fresh@products.ru, +7 (495) 555-12-34"
            ),
            Supplier(
                name="ООО Стройматериалы",
                contact_info="order@stroymaterials.ru, +7 (499) 111-22-33"
            ),
        ]
        
        db.add_all(suppliers)
        db.commit()
        print(f"✓ Создано {len(suppliers)} поставщиков")
        
        # Создание товаров
        products = [
            # Товары первого поставщика (Электроника)
            Product(name="Ноутбук ASUS", supplier_id=1, price=55000.00),
            Product(name="Смартфон Samsung", supplier_id=1, price=35000.00),
            Product(name="Наушники Sony", supplier_id=1, price=5000.00),
            Product(name="Клавиатура Logitech", supplier_id=1, price=3500.00),
            
            # Товары второго поставщика (Мебель)
            Product(name="Стол письменный", supplier_id=2, price=12000.00),
            Product(name="Кресло офисное", supplier_id=2, price=8500.00),
            Product(name="Шкаф для одежды", supplier_id=2, price=25000.00),
            
            # Товары третьего поставщика (Продукты)
            Product(name="Молоко 1л", supplier_id=3, price=85.00),
            Product(name="Хлеб белый", supplier_id=3, price=45.00),
            Product(name="Яйца 10шт", supplier_id=3, price=120.00),
            Product(name="Масло сливочное", supplier_id=3, price=250.00),
            
            # Товары четвертого поставщика (Стройматериалы)
            Product(name="Цемент мешок 50кг", supplier_id=4, price=450.00),
            Product(name="Кирпич красный", supplier_id=4, price=15.00),
            Product(name="Доска обрезная", supplier_id=4, price=5500.00),
        ]
        
        db.add_all(products)
        db.commit()
        print(f"✓ Создано {len(products)} товаров")
        
        # Создание продаж (за последние 30 дней)
        sales = []
        now = datetime.now(UTC)
        
        for i in range(50):
            # Случайная дата в пределах последних 30 дней
            days_ago = i % 30
            sale_date = now - timedelta(days=days_ago)
            
            # Создаем продажу случайного товара
            product_id = (i % len(products)) + 1
            quantity = ((i % 5) + 1) * 2  # 2, 4, 6, 8, 10
            
            sale = Sale(
                product_id=product_id,
                quantity=quantity,
                sale_date=sale_date
            )
            sales.append(sale)
        
        db.add_all(sales)
        db.commit()
        print(f"✓ Создано {len(sales)} продаж")
        
        # Создание отгрузок (за последние 60 дней)
        shipments = []
        
        for i in range(30):
            # Случайная дата в пределах последних 60 дней
            days_ago = i * 2
            shipped_date = now - timedelta(days=days_ago)
            
            # Создаем отгрузку от случайного поставщика
            supplier_id = (i % len(suppliers)) + 1
            
            shipment = Shipment(
                supplier_id=supplier_id,
                shipped_at=shipped_date
            )
            shipments.append(shipment)
        
        db.add_all(shipments)
        db.commit()
        print(f"✓ Создано {len(shipments)} отгрузок")
        
        print("\n" + "=" * 60)
        print("✓ База данных успешно заполнена тестовыми данными!")
        print("=" * 60)
        
        # Вывод статистики
        print("\nСтатистика по базе данных:")
        print(f"  Поставщиков: {db.query(Supplier).count()}")
        print(f"  Товаров: {db.query(Product).count()}")
        print(f"  Продаж: {db.query(Sale).count()}")
        print(f"  Отгрузок: {db.query(Shipment).count()}")
        
        print("\nСписок поставщиков:")
        for supplier in db.query(Supplier).all():
            product_count = db.query(Product).filter(
                Product.supplier_id == supplier.id
            ).count()
            print(f"  ID {supplier.id}: {supplier.name} ({product_count} товаров)")
        
    except Exception as e:
        print(f"\n✗ Ошибка при заполнении базы данных: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    populate_database()
