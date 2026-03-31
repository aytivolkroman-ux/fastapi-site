import asyncio
from sqlalchemy import select, func
from app.database import AsyncSessionLocal, engine, Base
from app.models.category import Category
from app.models.product import Product

# Функция для создания категорий (теперь асинхронная)
async def create_categories(db):
    categories_data = [
        {"name": "Electronics", "slug": "electronics"},
        {"name": "Clothing", "slug": "clothing"},
        {"name": "Books", "slug": "books"},
        {"name": "Home & Garden", "slug": "home-garden"},
    ]

    categories = {}
    for cat_data in categories_data:
        category = Category(**cat_data)
        db.add(category)
        categories[cat_data["slug"]] = category

    await db.commit() # AWAIT

    for category in categories.values():
        await db.refresh(category) # AWAIT

    return categories

async def create_products(db, categories):
    products_data = [
        {
            "name": "Wireless Headphones",
            "description": "High-quality wireless headphones...",
            "price": 299.99,
            "category_id": categories["electronics"].id,
            "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400"
        },
        # ... остальные товары (просто добавь их сюда из своего списка)
    ]

    for product_data in products_data:
        product = Product(**product_data)
        db.add(product)

    await db.commit() # AWAIT
    print(f"✅ Created {len(products_data)} products")

async def seed_database():
    print("🚀 Starting async database seeding...")

    # В асинхронном скрипте таблицы создаются так:
    async with engine.begin() as conn:
        # Если хочешь очистить базу перед сидом, можно раскомментировать:
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Database tables ensured")

    async with AsyncSessionLocal() as db: # Используем асинхронную сессию
        try:
            # Проверка наличия данных (асинхронная)
            result = await db.execute(select(func.count(Category.id)))
            count = result.scalar()
            
            if count > 0:
                print("⚠️ Database already contains data. Skipping seed.")
                return

            print("📁 Creating categories...")
            categories = await create_categories(db)
            
            print("📦 Creating products...")
            await create_products(db, categories)

            print("🎉 Database seeding completed successfully!")

        except Exception as e:
            print(f"❌ Error during seeding: {e}")
            await db.rollback()
        finally:
            await db.close()

if __name__ == "__main__":
    # Запускаем асинхронный цикл событий
    asyncio.run(seed_database())
    