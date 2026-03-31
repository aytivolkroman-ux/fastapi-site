from pydantic import BaseModel, Field, ConfigDict


class CartItemBase(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
    user_id: int | None = None
    session_id: str | None = None


class CartItemAdd(CartItemBase):
    quantity: int = Field(1, gt=0)


class CartItemUpdate(CartItemBase):
    pass


class CartItemResponse(BaseModel):
    product_id: int
    quantity: int
    name: str = Field(..., description="Название товара")
    price: float = Field(..., description="Текущая цена")
    subtotal: float = Field(..., description="quantity * price")
    image_url: str | None = None
    user_id: int | None = None
    session_id: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CartResponse(BaseModel):
    user_id: int | None = None
    session_id: str | None = None
    
    items: list[CartItemResponse] = []
    total: float = Field(..., description="Общая стоимость корзины")

    model_config = ConfigDict(from_attributes=True)
