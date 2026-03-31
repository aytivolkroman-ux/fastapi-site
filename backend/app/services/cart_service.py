from ..repositories.cart_repository import CartRepository
from ..schemas.cart import CartItemAdd, CartItemUpdate, CartResponse, CartItemResponse
from ..models.cart_result import CartResult
from fastapi import HTTPException, status


class CartService:
    def __init__(self, cart_repo: CartRepository):
        self.cart_repo = cart_repo


    async def get_cart(self, user_id: int | None = None, session_id: str | None = None) -> CartResponse:
        """Получает корзину пользователя"""
        cart = await self.cart_repo.get_or_create_cart(user_id=user_id, session_id=session_id)
        if not cart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Корзина не найдена"
            )

        items_list = []
        for item in cart.items:
            item_data = {
                'product_id': item.product_id,
                'quantity': item.quantity,
                'name': item.product.name,
                'price': item.product.price,
                'subtotal': item.product.price * item.quantity,
                'image_url': item.product.image_url,
                'user_id': cart.owner_id,
                'session_id': cart.session_id
            }
            response_item = CartItemResponse.model_validate(item_data)
            items_list.append(response_item)
        
        total = sum(item.subtotal for item in items_list)
        
        return CartResponse(
            user_id=cart.owner_id,
            session_id=cart.session_id,
            items=items_list,
            total=total
        )


    async def add_item(self, item_data: CartItemAdd) -> CartResponse:
        """Добавляет товар в корзину"""
        result = await self.cart_repo.add_item(item_data)
        
        match result:
            case CartResult.INVALID_AUTHENTICATION_PARAMS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Требуется user_id или session_id"
                )
            case CartResult.PRODUCT_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Товар не найден"
                )
            case CartResult.CART_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Корзина не найдена"
                )
            case CartResult.SUCCESS:
                return await self.get_cart(user_id=item_data.user_id, session_id=item_data.session_id)


    async def update_item(self, item_data: CartItemUpdate) -> CartResponse:
        """Обновляет количество товара в корзине"""
        result = await self.cart_repo.update_item_quantity(item_data)
        
        match result:
            case CartResult.INVALID_AUTHENTICATION_PARAMS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Требуется user_id или session_id"
                )
            case CartResult.CART_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Корзина не найдена"
                )
            case CartResult.ITEM_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Товар не найден в корзине"
                )
            case CartResult.SUCCESS:
                return await self.get_cart(user_id=item_data.user_id, session_id=item_data.session_id)


    async def clear_cart(self, user_id: int | None = None, session_id: str | None = None) -> bool:
        """Очищает корзину"""
        result = await self.cart_repo.delete(user_id=user_id, session_id=session_id)
        
        match result:
            case CartResult.INVALID_AUTHENTICATION_PARAMS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Требуется user_id или session_id"
                )
            case CartResult.CART_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Корзина не найдена"
                )
            case CartResult.SUCCESS:
                return True
