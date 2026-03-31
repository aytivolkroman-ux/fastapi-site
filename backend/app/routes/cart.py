from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict
from ..database import get_db
from ..services.cart_service import CartService
from ..schemas.cart import CartItemCreate, CartItemUpdate, CartResponse
from pydantic import BaseModel

router = APIRouter(
    prefix="/api/cart",
    tags=["cart"]
)

class AddToCartRequest(BaseModel):
    product_id: int
    quantity: int
    cart: Dict[int, int] = {}

class UpdateCartRequest(BaseModel):
    product_id: int
    quantity: int
    cart: Dict[int, int] = {}

class RemoveFromCartRequest(BaseModel):
    cart: Dict[int, int] = {}

@router.post("/add", status_code=status.HTTP_200_OK)
async def add_to_cart(request: AddToCartRequest, db: AsyncSession = Depends(get_db)):
    """
    Добавляет товар в корзину. 
    Принимает текущее состояние корзины и данные нового товара.
    """
    service = CartService(db)
    item = CartItemCreate(product_id=request.product_id, quantity=request.quantity)
    updated_cart = await service.add_to_cart(request.cart, item)
    return {"cart": updated_cart}

@router.post("", response_model=CartResponse, status_code=status.HTTP_200_OK)
async def get_cart(cart_data: Dict[int, int], db: AsyncSession = Depends(get_db)):
    """
    Получает полную информацию о товарах в корзине на основе словаря ID:Количество.
    """
    service = CartService(db)
    return await service.get_cart_details(cart_data)

@router.put("/update", status_code=status.HTTP_200_OK)
async def update_cart_item(request: UpdateCartRequest, db: AsyncSession = Depends(get_db)):
    """
    Обновляет количество конкретного товара в существующей корзине.
    """
    service = CartService(db)
    item = CartItemUpdate(product_id=request.product_id, quantity=request.quantity)
    updated_cart = await service.update_cart_item(request.cart, item)
    return {"cart": updated_cart}

@router.delete("/remove/{product_id}", status_code=status.HTTP_200_OK)
async def remove_from_cart(product_id: int, request: RemoveFromCartRequest, db: AsyncSession = Depends(get_db)):
    """
    Удаляет товар из корзины по его ID.
    """
    service = CartService(db)
    updated_cart = await service.remove_from_cart(request.cart, product_id)
    return {"cart": updated_cart}
    