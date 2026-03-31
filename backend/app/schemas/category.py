from pydantic import BaseModel, Field, ConfigDict


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: str = Field(..., min_length=2, max_length=100, description="URL-идентификатор (slug)")


class CategoryCreate(CategoryBase):
    parent_id: int | None = Field(None, description="ID родительской категории")



class CategoryUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=100)
    slug: str | None = Field(None, min_length=2, max_length=100)
    parent_id: int | None = Field(None)


class CategoryResponse(CategoryBase):
    id: int
    parent_id: int | None
    owner_id: int = Field(..., description="ID пользователя, создавшего категорию")
    children: list["CategoryResponse"] = Field(default=[], description="Список подкатегорий-объектов класса рекурсивно")

    model_config = ConfigDict(from_attributes=True)

# Пересборка модели для поддержки рекурсии в children
CategoryResponse.model_rebuild()


class CategoryListResponse(BaseModel):
    categories: list[CategoryResponse]
    total: int = Field(..., description="Общее количество категорий")
    
    model_config = ConfigDict(from_attributes=True)
