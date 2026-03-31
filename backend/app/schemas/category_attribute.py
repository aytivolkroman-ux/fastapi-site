from pydantic import BaseModel, Field, ConfigDict


class CategoryAttributeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Название характеристики")
    attribute_type: str = Field(..., description="Тип: text, int, float, select, boolean")
    is_required: bool = Field(default=False, description="Обязательное ли поле")


class CategoryAttributeCreate(CategoryAttributeBase):
    category_id: int = Field(..., description="ID категории")


class CategoryAttributeUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    attribute_type: str | None = Field(None)
    is_required: bool | None = Field(None)


class CategoryAttributeResponse(CategoryAttributeBase):
    id: int
    category_id: int

    model_config = ConfigDict(from_attributes=True)


class CategoryAttributeListResponse(BaseModel):
    attributes: list[CategoryAttributeResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)


class ProductAttributeValueBase(BaseModel):
    attribute_id: int = Field(..., description="ID шаблона характеристики")
    value: str = Field(..., min_length=1, max_length=500, description="Значение")


class ProductAttributeValueCreate(ProductAttributeValueBase):
    pass


class ProductAttributeValueUpdate(BaseModel):
    value: str | None = Field(None, min_length=1, max_length=500)


class ProductAttributeValueResponse(BaseModel):
    id: int
    product_id: int
    attribute_id: int
    attribute_name: str = Field(..., description="Название характеристики")
    value: str

    model_config = ConfigDict(from_attributes=True)


class ProductAttributeValueListResponse(BaseModel):
    values: list[ProductAttributeValueResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)
