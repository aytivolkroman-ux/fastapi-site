from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from ..models.order import OrderStatus


class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    fixed_price: float = Field(..., description="Цена на момент покупки")


class OrderItemResponse(OrderItemBase):
    id: int
    name: str = Field(..., description="Название товара")
    image_url: str | None = Field(None, description="Ссылка на фото")
    subtotal: float = Field(..., description="quantity * fixed_price")

    model_config = ConfigDict(from_attributes=True)


class OrderCreate(BaseModel):
    user_id: int
    status: OrderStatus = Field(default=OrderStatus.PENDING_PAYMENT)
    total_price: float = Field(..., description="Полная сумма заказа")
    items: list[OrderItemBase] = Field(..., description="Список позиций")


class OrderResponse(OrderCreate):
    id: int
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


class OrderListResponse(BaseModel):
    orders: list[OrderResponse]
    total: int = Field(..., description="Общее количество заказов")
    
    model_config = ConfigDict(from_attributes=True)
