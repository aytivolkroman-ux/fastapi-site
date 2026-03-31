from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete as sqlalchemy_delete, func
from sqlalchemy.orm import selectinload

from ..models.product import Product
from ..models.category import Category
from ..models.category_attribute import ProductAttributeValue
from ..schemas.product import ProductCreate, ProductUpdate


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_by_id(self, product_id: int) -> Product | None:
        """Получает товар по ID со всеми связями"""
        from ..models.category_attribute import ProductAttributeValue
        query = (
            select(Product)
            .options(
                selectinload(Product.categories),
                selectinload(Product.attribute_values)
                .selectinload(ProductAttributeValue.attribute_definition)
            )
            .where(Product.id == product_id)
        )
        result = await self.db.execute(query)
        return result.scalars().one_or_none()


    async def get_full_category_chains_up(self, category_ids: list[int]) -> list[Category]:
        """Рекурсивно находит все родительские категории для добавления в список категорий"""
        if not category_ids:
            return []

        recursive_query = (
            select(Category)
            .where(Category.id.in_(category_ids))
            .cte(name="category_tree_up", recursive=True)
        )

        alias = recursive_query.alias()
        parent_query = select(Category).join(alias, Category.id == alias.c.parent_id)
        final_query = recursive_query.union_all(parent_query)
        
        result = await self.db.execute(select(Category).from_statement(select(final_query)))
        return list(result.scalars().unique().all())


    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Product]:
        """Получает товары с пагинацией"""
        products_query = (
            select(Product)
            .options(
                selectinload(Product.categories),
                selectinload(Product.attribute_values).selectinload(ProductAttributeValue.attribute_definition)
            )
            .limit(limit)
            .offset(offset)
        )
        products_result = await self.db.execute(products_query)
        return list(products_result.scalars().unique().all())


    async def count(self, category_ids: list[int] | None = None) -> int:
        """Считает количество товаров с опциональной фильтрацией по категориям"""
        count_query = select(func.count()).select_from(Product)
        
        if category_ids:
            count_query = (
                count_query
                .join(Product.categories)
                .where(Category.id.in_(category_ids))
            )
        
        count_result = await self.db.execute(count_query)
        return count_result.scalar() or 0


    async def get_by_categories(self, category_ids: list[int]) -> list[Product]:
        """Получает товары по категориям"""
        query = (
            select(Product)
            .options(selectinload(Product.categories))
            .join(Product.categories)
            .where(Category.id.in_(category_ids))
        )
        result = await self.db.execute(query)
        return list(result.scalars().unique().all())


    async def get_multiple_by_ids(self, ids: list[int]) -> list[Product]:
        """Получает несколько товаров по ID"""
        query = (
            select(Product)
            .options(selectinload(Product.categories))
            .where(Product.id.in_(ids))
        )
        result = await self.db.execute(query)
        return list(result.scalars().unique().all())


    async def create(product_data: ProductCreate, owner_id: int, all_categories: list) -> Product | None:
        """Создает товар с уже валидированными категориями и атрибутами"""
        data = product_data.model_dump(exclude={"category_ids", "attribute_values"})
        db_product = Product(**data, owner_id=owner_id, categories=all_categories)

        self.db.add(db_product)
        await self.db.flush()
        
        if product_data.attribute_values:
            for attr_value in product_data.attribute_values:
                db_attr_value = ProductAttributeValue(
                    attribute_id=attr_value["attribute_id"],
                    value=attr_value["value"]
                )
                db_product.attribute_values.append(db_attr_value)
        
        await self.db.commit()
        return await self.get_by_id(db_product.id)



    async def update(self, product_id: int, product_data: ProductUpdate) -> Product | None:
        """Обновляет товар, категории и значения атрибутов"""
        db_product = await self.get_by_id(product_id)
        if not db_product:
            return None

        update_data = product_data.model_dump(exclude_unset=True)

        if "category_ids" in update_data:
            cat_ids = update_data.pop("category_ids")
            db_product.categories = await self.get_full_category_chains_up(cat_ids)

        if "attribute_values" in update_data:
            attr_values = update_data.pop("attribute_values")

            db_product.attribute_values = []
            await self.db.flush()
            
            for attr_value in attr_values:
                db_attr_value = ProductAttributeValue(
                    attribute_id=attr_value["attribute_id"],
                    value=attr_value["value"]
                )
                db_product.attribute_values.append(db_attr_value)

        for key, value in update_data.items():
            setattr(db_product, key, value)

        await self.db.commit()
        return await self.get_by_id(product_id)


    async def delete(self, product_id: int) -> bool:
        """Удаляет товар по ID"""
        db_product = await self.get_by_id(product_id)
        if not db_product:
            return False
        
        await sqlalchemy_delete(db_product)
        await self.db.commit()
        return True
