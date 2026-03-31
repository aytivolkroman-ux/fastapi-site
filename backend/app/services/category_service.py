from ..repositories.category_repository import CategoryRepository
from ..schemas.category import CategoryCreate, CategoryUpdate
from ..models.category import Category
from fastapi import HTTPException, status

class CategoryService:
    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo


    async def get_category_roots(self) -> list[Category]:
        """Возвращает только корневые категории"""
        return await self.category_repo.get_roots()


    async def get_category_by_id(self, category_id: int) -> Category:
        """Находит категорию по ID"""
        category = await self.category_repo.get_by_id(category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")
        return category


    async def create_category(self, category_data: CategoryCreate, owner_id: int) -> Category:
        """Создает категорию"""
        if category_data.parent_id:            
            parent = await self.category_repo.get_by_id(category_data.parent_id)
            if not parent:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail=f"Родительская категория с ID {category_data.parent_id} не найдена"
                )

        result = await self.category_repo.create(category_data, owner_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось создать категорию"
            )
        
        return result


    async def update_category(self, category_id: int, update_data: CategoryUpdate) -> Category:
        """Обновляет данные категории"""
        existing = await self.category_repo.get_by_id(category_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Категория не найдена"
            )
        
        if update_data.parent_id == category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Категория не может быть родительской для самой себя"
            )
        
        if update_data.parent_id is not None:
            parent = await self.category_repo.get_by_id(update_data.parent_id)
            if not parent:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail=f"Родительская категория с ID {update_data.parent_id} не найдена"
                )
        
        result = await self.category_repo.update(category_id, update_data)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось обновить категорию"
            )

        return result


    async def remove_category(self, category_id: int) -> bool:
        """Удаляет категорию, её дети становятся корневыми"""
        existing = await self.category_repo.get_by_id(category_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Категория не найдена"
            )
        
        success = await self.category_repo.delete(category_id)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось удалить категорию"
            )

        return True
