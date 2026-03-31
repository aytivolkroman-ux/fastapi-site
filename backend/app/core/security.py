from datetime import datetime, timedelta
from typing import Any, Union
from jose import jwt
from passlib.context import CryptContext
from .config import settings
from datetime import datetime, timezone


pwd_context = CryptContext(schemes=[settings.PASSWORD_ALGORITHM], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Сравнивает чистый пароль с хешем из базы"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Хэширует пароль"""
    return pwd_context.hash(password)


def create_access_token(email: str) -> str:
    """Создает JWT токен, в который зашит email"""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"exp": expire, "sub": email}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
