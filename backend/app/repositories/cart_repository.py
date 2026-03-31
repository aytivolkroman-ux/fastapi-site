from sqlalchemy import select, delete as sqlalchemy_delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.cart import Cart, CartItem
from ..models.product import Product
from ..schemas.cart import CartItemAdd, CartItemUpdate

from ..models.cart_result import CartResult


class CartRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_or_create_cart(self, user_id: int | None = None, session_id: str | None = None) -> Cart | None:
        """Получает или создает корзину"""
        if not user_id and not session_id:
            return None

        query = (
            select(Cart)
            .options(selectinload(Cart.items).joinedload(CartItem.product))
        )

        if user_id:
            query = query.where(Cart.owner_id == user_id)
        else:
            query = query.where(Cart.session_id == session_id)

        result = await self.db.execute(query)
        db_cart = result.scalars().one_or_none()

        if not db_cart:
            db_cart = Cart(owner_id=user_id, session_id=session_id)
            self.db.add(db_cart)
            setattr(db_cart, "items", [])
            await self.db.commit()
            await self.db.refresh(db_cart)
            return db_cart
        return db_cart


    async def add_item(self, item_data: CartItemAdd) -> CartResult:
        """Добавляет товар в корзину или для существующих к кол-ву, по умолчанию 1"""
        if not item_data.user_id and not item_data.session_id:
            return CartResult.INVALID_AUTHENTICATION_PARAMS

        product_query = select(Product).where(Product.id == item_data.product_id)
        product_result = await self.db.execute(product_query)
        if not product_result.scalars().first():
            return CartResult.PRODUCT_NOT_FOUND

        db_cart = await self.get_or_create_cart(
            user_id=item_data.user_id,
            session_id=item_data.session_id
        )
        if not db_cart:
            return CartResult.CART_NOT_FOUND

        item_query = select(CartItem).where(
            CartItem.db_cart_id == db_cart.id,
            CartItem.product_id == item_data.product_id
        )
        result = await self.db.execute(item_query)
        existing_item = result.scalars().first()

        if existing_item:
            existing_item.quantity += item_data.quantity
        else:
            new_item = CartItem(
                db_cart_id=db_cart.id,
                product_id=item_data.product_id,
                quantity=item_data.quantity
            )
            self.db.add(new_item)

        await self.db.commit()
        return CartResult.SUCCESS


    async def update_item_quantity(self, item_data: CartItemUpdate) -> CartResult:
        """Обновляет количество товара (заменяет старое значение)"""
        if not item_data.user_id and not item_data.session_id:
            return CartResult.INVALID_AUTHENTICATION_PARAMS

        db_cart = await self.get_or_create_cart(
            user_id=item_data.user_id,
            session_id=item_data.session_id
        )
        if not db_cart:
            return CartResult.CART_NOT_FOUND

        item_query = select(CartItem).where(
            CartItem.db_cart_id == db_cart.id,
            CartItem.product_id == item_data.product_id
        )
        result = await self.db.execute(item_query)
        item = result.scalars().one_or_none()

        if not item:
            return CartResult.ITEM_NOT_FOUND

        item.quantity = item_data.quantity
        await self.db.commit()
        return CartResult.SUCCESS


    async def delete(self, user_id: int | None = None, session_id: str | None = None) -> CartResult:
        """Удаляет корзину"""
        if not user_id and not session_id:
            return CartResult.INVALID_AUTHENTICATION_PARAMS

        db_cart = await self.get_or_create_cart(user_id=user_id, session_id=session_id)
        if not db_cart:
            return CartResult.CART_NOT_FOUND

        await sqlalchemy_delete(db_cart)
        await self.db.commit()
        return CartResult.SUCCESS
