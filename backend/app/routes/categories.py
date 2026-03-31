from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from ..database import get_db
from ..services.category_service import CategoryService
from ..schemas.category import CategoryResponse, CategoryCreate, CategoryUpdate

router = APIRouter(
    prefix="/api/categories",
    tags=['categories']
)

@router.get("", response_model=List[CategoryResponse], status_code=status.HTTP_200_OK)
async def get_categories(db: AsyncSession = Depends(get_db)):
    """
    Возвращает плоский список всех существующих категорий.
    """
    service = CategoryService(db)
    return await service.get_all_categories()

@router.get("/roots", response_model=List[CategoryResponse], status_code=status.HTTP_200_OK)
async def get_root_categories(db: AsyncSession = Depends(get_db)):
    """
    Возвращает только родительские (верхнеуровневые) категории.
    """
    service = CategoryService(db)
    return await service.get_root_categories()

@router.get('/{category_id}', response_model=CategoryResponse, status_code=status.HTTP_200_OK)
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)):
    """
    Получает детальную информацию о конкретной категории по её ID.
    """
    service = CategoryService(db)
    return await service.get_category_by_id(category_id)

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(category_data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    """
    Создает новую категорию. Требуется наличие прав администратора (на уровне сервиса/зависимостей).
    """
    service = CategoryService(db)
    return await service.create_category(category_data)

@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(category_id: int, category_data: CategoryUpdate, db: AsyncSession = Depends(get_db)):
    """
    Частично обновляет данные категории (название, slug или родителя).
    """
    service = CategoryService(db)
    return await service.update_category(category_id, category_data)

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, db: AsyncSession = Depends(get_db)):
    """
    Удаляет категорию. Влияние на дочерние категории зависит от настроек ON DELETE в БД.
    """
    service = CategoryService(db)
    await service.delete_category(category_id)
    return None
    