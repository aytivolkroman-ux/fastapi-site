from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Сырой пароль от клиента")


class UserProfileUpdate(BaseModel):
    """Схема обновления данных пользователя"""
    username: str | None = None
    email: EmailStr | None = None
    password: str | None = None


class UserRoleUpdate(BaseModel):
    """Схема для управления флагами"""
    is_seller: bool | None = None
    is_admin: bool | None = None
    is_verified: bool | None = None


class UserResponse(UserBase):
    id: int
    is_verified: bool
    is_admin: bool
    is_seller: bool
    
    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int = Field(..., description="Общее количество пользователей")
    
    model_config = ConfigDict(from_attributes=True)
