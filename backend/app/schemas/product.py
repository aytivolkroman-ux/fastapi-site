from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from .category import CategoryResponse
from .category_attribute import ProductAttributeValueResponse


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None)
    price: float = Field(..., gt=0)
    image_url: str | None = Field(None, description="URL изображения")


class ProductCreate(ProductBase):
    category_ids: list[int] = Field(..., description="Список ID категорий для привязки")
    main_category_id: int = Field(..., description="Главная категория (для определения параметров)")
    attribute_values: list[dict] = Field(default=[], description="Значения параметров [{attribute_id, value}]")


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None)
    price: float | None = Field(None, gt=0)
    category_ids: list[int] | None = Field(None)
    image_url: str | None = Field(None)
    main_category_id: int = Field(..., description="Главная категория (для определения параметров)")
    attribute_values: list[dict] | None = Field(None, description="Значения параметров [{attribute_id, value}]")


class ProductResponse(ProductBase):
    id: int
    owner_id: int = Field(..., "ID пользователя, создавшего продукт")
    main_category_id: int = Field(..., description="Главная категория")
    created_at: datetime
    categories: list[CategoryResponse] = Field(..., description="Список привязанных категорий")
    attribute_values: list[ProductAttributeValueResponse] = Field(default=[], description="Значения параметров")

    model_config = ConfigDict(from_attributes=True)


class ProductListResponse(BaseModel):
    products: list[ProductResponse]
    total: int = Field(..., description="Общее количество найденных товаров")
    
    model_config = ConfigDict(from_attributes=True)
