from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from ..database import get_db
from ..services.product_service import ProductService
from ..schemas.product import ProductResponse, ProductListResponse, ProductCreate, ProductUpdate

router = APIRouter(
    prefix="/api/products",
    tags=["products"]
)

@router.get("", response_model=ProductListResponse, status_code=status.HTTP_200_OK)
async def get_products(db: AsyncSession = Depends(get_db)):
    """
    Возвращает список всех товаров с поддержкой пагинации (если реализовано в сервисе).
    """
    service = ProductService(db)
    return await service.get_all_products()

@router.get("/{product_id}", response_model=ProductResponse, status_code=status.HTTP_200_OK)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """
    Получает полную информацию о товаре, включая привязанные категории.
    """
    service = ProductService(db)
    return await service.get_product_by_id(product_id)

@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(product_data: ProductCreate, db: AsyncSession = Depends(get_db)):
    """
    Создает новый товар и привязывает его к указанным категориям.
    """
    service = ProductService(db)
    return await service.create_product(product_data)

@router.patch("/{product_id}", response_model=ProductResponse, status_code=status.HTTP_200_OK)
async def update_product(product_id: int, product_data: ProductUpdate, db: AsyncSession = Depends(get_db)):
    """
    Обновляет данные товара. При передаче новых category_ids старые связи заменяются.
    """
    service = ProductService(db)
    return await service.update_product(product_id, product_data)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """
    Удаляет товар из базы данных.
    """
    service = ProductService(db)
    await service.delete_product(product_id)
    return None

@router.get("/filter/categories", response_model=ProductListResponse, status_code=status.HTTP_200_OK)
async def get_products_by_categories(category_ids: List[int] = Query(...), db: AsyncSession = Depends(get_db)):
    """
    Фильтрует товары по списку категорий. Возвращает товары, входящие во все указанные категории.
    """
    service = ProductService(db)
    return await service.get_products_by_categories(category_ids)
    