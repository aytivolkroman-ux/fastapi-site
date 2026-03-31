from sqlalchemy import select, delete as sqlalchemy_delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List

from ..models.order import Order, OrderItem, OrderStatus
from ..models.cart import Cart, CartItem
from ..models.product import Product

class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def create_from_cart(self, user_id: int, cart_id: int) -> Order | None:
        """Главный метод: превращает корзину в заказ при оплате"""
        cart_query = (
            select(Cart)
            .options(selectinload(Cart.items).joinedload(CartItem.product))
            .where(Cart.id == cart_id)
        )
        result = await self.db.execute(cart_query)
        db_cart = result.scalars().first()
        if not db_cart or not db_cart.items:
            return None

        total_price = 0
        order_items = []
        
        for c_item in db_cart.items:
            item_price = c_item.product.price * c_item.quantity
            total_price += item_price
            
            order_items.append(OrderItem(
                product_id=c_item.product_id,
                quantity=c_item.quantity,
                fixed_price=c_item.product.price
            ))

        new_order = Order(
            user_id=user_id,
            total_price=total_price,
            status=OrderStatus.PENDING_PAYMENT,
            items=order_items
        )

        self.db.add(new_order)

        delete_cart_items_query = sqlalchemy_delete(CartItem).where(CartItem.cart_id == cart_id)
        await self.db.execute(delete_cart_items_query)

        await self.db.commit()
        await self.db.refresh(new_order)
        return new_order


    async def get_user_orders(self, user_id: int) -> List[Order]:
        """История заказов пользователя"""
        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def get_order_by_id(self, order_id: int) -> Order | None:
        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
        )
        result = await self.db.execute(query)
        return result.scalars().first()

