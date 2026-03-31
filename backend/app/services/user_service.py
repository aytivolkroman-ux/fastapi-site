from ..repositories.user_repository import UserRepository
from ..schemas.user import UserCreate, UserProfileUpdate, UserRoleUpdate
from ..models.user import User
from fastapi import HTTPException, status

class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo


    async def register_user(self, user_data: UserCreate) -> User:
        """Регистрирует нового пользователя по уникальному email"""
        existing_user = await self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь с таким email уже зарегистрирован")
        return await self.user_repo.create(user_data)


    async def get_user_by_id(self, user_id: int) -> User:
        """Находит профиль пользователя"""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
        return user


    async def update_profile(self, user_id: int, user_data: UserProfileUpdate) -> User:
        """Обновляет личные данные пользователя (кроме статусов и прав)"""
        updated_user = await self.user_repo.update_profile(user_id, user_data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="Не удалось обновить профиль")
        return updated_user


    async def change_user_roles(self, user_id: int, role_data: UserRoleUpdate) -> User:
        """Изменяет права доступа и флаги статусов"""
        updated_user = await self.user_repo.update_roles(user_id, role_data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        return updated_user


    async def delete_account(self, user_id: int) -> bool:
        """Удаляет аккаунт пользователя"""
        success = await self.user_repo.delete(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        return True
