from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete as sqlalchemy_delete
from sqlalchemy.orm import selectinload

from ..models.category_attribute import CategoryAttribute, ProductAttributeValue
from ..schemas.category_attribute import CategoryAttributeCreate, CategoryAttributeUpdate


class CategoryAttributeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_by_id(self, attribute_id: int) -> CategoryAttribute | None:
        """Получает шаблон характеристики по ID"""
        query = select(CategoryAttribute).where(CategoryAttribute.id == attribute_id)
        result = await self.db.execute(query)
        return result.scalars().first()


    async def get_by_category(self, category_id: int) -> list[CategoryAttribute]:
        """Получает все шаблоны характеристик для категории"""
        query = select(CategoryAttribute).where(CategoryAttribute.category_id == category_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def get_required_by_category(self, category_id: int) -> list[CategoryAttribute]:
        """Получает только обязательные шаблоны для категории"""
        query = (
            select(CategoryAttribute)
            .where(CategoryAttribute.category_id == category_id)
            .where(CategoryAttribute.is_required == True)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def create(self, data: CategoryAttributeCreate) -> CategoryAttribute:
        """Создает шаблон характеристики"""
        db_attr = CategoryAttribute(**data.model_dump())
        self.db.add(db_attr)
        await self.db.commit()
        await self.db.refresh(db_attr)
        return db_attr


    async def update(self, attribute_id: int, data: CategoryAttributeUpdate) -> CategoryAttribute | None:
        """Обновляет шаблон характеристики"""
        db_attr = await self.get_by_id(attribute_id)
        if not db_attr:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_attr, key, value)

        await self.db.commit()
        await self.db.refresh(db_attr)
        return db_attr


    async def delete(self, attribute_id: int) -> bool:
        """Удаляет шаблон характеристики"""
        db_attr = await self.get_by_id(attribute_id)
        if not db_attr:
            return False

        await sqlalchemy_delete(db_attr)
        await self.db.commit()
        return True


class ProductAttributeValueRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_by_product(self, product_id: int) -> list[ProductAttributeValue]:
        """Получает все значения характеристик для товара"""
        query = (
            select(ProductAttributeValue)
            .options(selectinload(ProductAttributeValue.attribute_definition))
            .where(ProductAttributeValue.product_id == product_id)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def get_by_id(self, value_id: int) -> ProductAttributeValue | None:
        """Получает значение характеристики по ID"""
        query = select(ProductAttributeValue).where(ProductAttributeValue.id == value_id)
        result = await self.db.execute(query)
        return result.scalars().first()


    async def create_or_update(self, product_id: int, attribute_id: int, value: str) -> ProductAttributeValue:
        """Создает или обновляет значение характеристики"""
        # Проверяем существование
        query = (
            select(ProductAttributeValue)
            .where(ProductAttributeValue.product_id == product_id)
            .where(ProductAttributeValue.attribute_id == attribute_id)
        )
        result = await self.db.execute(query)
        existing = result.scalars().first()

        if existing:
            existing.value = value
            await self.db.commit()
            await self.db.refresh(existing)
            return existing
        else:
            db_value = ProductAttributeValue(
                product_id=product_id,
                attribute_id=attribute_id,
                value=value
            )
            self.db.add(db_value)
            await self.db.commit()
            await self.db.refresh(db_value)
            return db_value


    async def delete(self, value_id: int) -> bool:
        """Удаляет значение характеристики"""
        db_value = await self.get_by_id(value_id)
        if not db_value:
            return False

        await sqlalchemy_delete(db_value)
        await self.db.commit()
        return True


    async def delete_by_product(self, product_id: int) -> None:
        """Удаляет все значения характеристик для товара"""
        query = (
            sqlalchemy_delete(ProductAttributeValue)
            .where(ProductAttributeValue.product_id == product_id)
        )
        await self.db.execute(query)
        await self.db.commit()
