from sqlalchemy import select, delete as sqlalchemy_delete
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from passlib.context import CryptContext

from ..models.user import User
from ..schemas.user import UserCreate, UserProfileUpdate, UserRoleUpdate
from ..core.config import settings


pwd_context = CryptContext(schemes=[settings.PASSWORD_ALGORITHM], deprecated="auto")

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def create(self, user_data: UserCreate) -> User:
        """Создает нового пользователя с зашифрованным паролем"""
        data = user_data.model_dump()
        raw_password = data.pop("password")
        
        hashed_pwd = pwd_context.hash(raw_password)
        
        db_user = User(
            username=data["username"],
            email=data["email"],
            hashed_password=hashed_pwd
        )
        
        self.db.add(db_user)
        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user
  

    async def get_by_id(self, user_id: int) -> User | None:
        """Получает пользователя по ID"""
        query = select(User).where(User.id == user_id)
        result = await self.db.execute(query)
        return result.scalars().first()


    async def get_by_ids(self, user_ids: List[int]) -> List[User]:
        """Получает пользователя по ID"""
        query = select(User).where(User.id.in_(user_ids))
        result = await self.db.execute(query)
        return result.scalars().all()


    async def update_profile(self, user_id: int, user_data: UserProfileUpdate) -> User | None:
        """Обновляет личные данные"""
        db_user = await self.get_by_id(user_id)
        if not db_user:
            return None

        update_dict = user_data.model_dump(exclude_unset=True)
        
        if "password" in update_dict:
            password = update_dict.pop("password")
            db_user.hashed_password = pwd_context.hash(password)

        for key, value in update_dict.items():
            setattr(db_user, key, value)

        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user


    async def update_roles(self, user_id: int, role_data: UserRoleUpdate) -> User | None:
        """Обновляет только флаги"""
        db_user = await self.get_by_id(user_id)
        if not db_user:
            return None

        update_dict = role_data.model_dump(exclude_unset=True)

        for key, value in update_dict.items():
            setattr(db_user, key, value)

        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user


    async def get_by_email(self, email: str) -> User | None:
        """Находит пользователя по email, по нему аутентификация"""
        query = select(User).where(User.email == email)
        result = await self.db.execute(query)
        return result.scalars().one_or_none()


    async def delete(self, user_id: int) -> bool:
        db_user = await self.get_by_id(user_id)
        if not db_user:
            return False
        
        await sqlalchemy_delete(db_user)
        await self.db.commit()
        return True
