from sqlalchemy import select, delete as sqlalchemy_delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.category import Category
from ..schemas.category import CategoryCreate, CategoryUpdate


class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_all_categories(self) -> list[Category]:
        """Получает полный плоский список всех категорий"""
        query = select(Category).order_by(Category.id)
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def get_roots(self) -> list[Category]:
        """Получает только корневые категории, в том числе одиночные"""
        query = (
            select(Category)
            .where(Category.parent_id == None)
            .order_by(Category.id)
        )
        result = await self.db.execute(query)
        return list(result.scalars().unique().all())


    async def get_by_id(self, category_id: int) -> Category | None:
        """Найти категорию по ID с подгрузкой её прямых потомков"""
        recursive_query = (
            select(Category)
            .where(Category.id == category_id)
            .cte(name="category_tree_down", recursive=True)
        )
        
        alias = recursive_query.alias()
        children_query = select(Category).join(alias, Category.id == alias.c.children_id)
        final_query = recursive_query.union_all(children_query)

        result = await self.db.execute(select(Category).from_statement(select(final_query)))
        all_categories = result.scalars().unique().all()
        return next((c for c in all_categories if c.id == category_id), None)


    async def get_multiple_by_ids(self, ids: list[int]) -> list[Category]:
        """Получает несколько категорий по ID"""
        query = select(Category).where(Category.id.in_(ids))
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def create(self, category_data: CategoryCreate, owner_id: int) -> Category | None:
        """Создаёт новую категорию"""
        new_category = Category(
            **category_data.model_dump(),
            owner_id=owner_id
        )
        if not(new_category):
            return None

        self.db.add(new_category)
        await self.db.commit()
        await self.db.refresh(new_category)
        return await self.get_by_id(new_category.id)


    async def update(self, category_id: int, update_data: CategoryUpdate) -> Category | None:
        """Обновляет данные категории и возвращает актуальное состояние"""
        db_category = await self.get_by_id(category_id)
        if not db_category:
            return None

        update_dict = update_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(db_category, key, value)

        await self.db.commit()
        await self.db.refresh(db_category)
        return await self.get_by_id(db_category.id)


    async def delete(self, category_id: int) -> bool:
        """Удаляет категорию по ID"""
        db_category = await self.get_by_id(category_id)
        if not db_category:
            return False
        
        await sqlalchemy_delete(db_category)
        await self.db.commit()
        return True
