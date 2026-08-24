from typing import Generator, AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.core.config import settings
from app.core.database import get_db
from app.core.security import ALGORITHM
from app.models.domain import User
from app.schemas.auth import TokenPayload
from app.models.enums import UserRole
from app.schemas.exceptions import APIException

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"/auth/login"
)

async def get_current_user(
    db: AsyncSession = Depends(get_db), token: str = Depends(reusable_oauth2)
) -> User:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (jwt.JWTError, ValidationError):
        raise APIException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message="Could not validate credentials",
        )
    user = await db.scalar(select(User).where(User.id == UUID(token_data.sub)))
    if not user:
        raise APIException(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            message="User not found",
        )
    return user

def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    return current_user

def get_current_active_organiser(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role not in [UserRole.admin, UserRole.organiser]:
        raise APIException(
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
            message="The user doesn't have enough privileges"
        )
    return current_user

def get_current_active_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != UserRole.admin:
        raise APIException(
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
            message="The user doesn't have enough privileges"
        )
    return current_user
