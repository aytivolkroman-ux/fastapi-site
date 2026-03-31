from sqlalchemy import Column, Integer, Enum as sqlalchemy_Enum, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base

from enum import Enum


class OrderStatus(str, Enum):
    PENDING_PAYMENT = "ожидает оплаты"
    PACKING = "в сборке"
    IN_TRANSIT = "в пути"
    READY_FOR_PICKUP = "готов к выдаче"
    COMPLETED = "доставлен"
    CANCELLED = "отменён"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(sqlalchemy_Enum(OrderStatus), default=OrderStatus.PENDING_PAYMENT, nullable=False)
    total_price = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    fixed_price = Column(Float, nullable=False) 

    order = relationship("Order", back_populates="items")
    product = relationship("Product")
