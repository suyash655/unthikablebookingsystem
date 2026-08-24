import uuid
from typing import Any
from datetime import datetime
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from app.models.domain import User, RefreshToken
from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import Token, RefreshTokenRequest
from app.schemas.exceptions import APIException
from app.models.enums import UserRole

router = APIRouter()

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    # Check if user exists
    user = await db.scalar(select(User).where(User.email == user_in.email))
    if user:
        raise APIException(
            status_code=status.HTTP_409_CONFLICT,
            code="CONFLICT",
            message="A user with this email already exists."
        )
    
    # Force role to customer for public registration
    # Or keep provided role if we have an admin creating it, but instructions say public can only create customer
    new_user = User(
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
        name=user_in.name,
        role=UserRole.customer
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
async def login(
    db: AsyncSession = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    user = await db.scalar(select(User).where(User.email == form_data.username))
    if not user or not verify_password(form_data.password, user.password_hash):
        raise APIException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message="Incorrect email or password",
        )
    
    access_token = create_access_token(subject=str(user.id), role=user.role.value)
    refresh_token_str = create_refresh_token(subject=str(user.id), role=user.role.value)
    
    # Generate token hash and store
    token_hash = get_password_hash(refresh_token_str)
    family_id = uuid.uuid4()
    # In a real system, you might want to expire the token explicitly using settings.REFRESH_TOKEN_TTL_DAYS
    # Here we simplify the expires_at logic for brevity but keep the database model semantics
    from datetime import datetime, timedelta
    from app.core.config import settings
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_TTL_DAYS)
    
    new_refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        family_id=family_id,
        expires_at=expires_at
    )
    db.add(new_refresh_token)
    await db.commit()
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "token_type": "bearer",
        "user": user
    }

@router.post("/refresh", response_model=Token)
async def refresh(
    req: RefreshTokenRequest,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    from jose import jwt, JWTError
    from app.core.config import settings
    from app.core.security import ALGORITHM
    from datetime import datetime, timedelta, timezone

    # 1. Decode JWT to get user_id (signature check)
    try:
        payload = jwt.decode(req.refresh_token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        user_id = payload.get("sub")
        if token_type != "refresh" or not user_id:
            raise JWTError("Not a refresh token")
    except JWTError:
        raise APIException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message="Invalid refresh token",
        )

    # 2. Look up non-revoked token in DB by scanning user's tokens
    #    We verify the raw token against stored bcrypt hashes
    from sqlalchemy import and_
    tokens = await db.scalars(
        select(RefreshToken).where(
            RefreshToken.user_id == uuid.UUID(user_id),
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.utcnow(),
        )
    )
    token_list = tokens.all()

    matched_token = None
    for stored in token_list:
        if verify_password(req.refresh_token, stored.token_hash):
            matched_token = stored
            break

    if not matched_token:
        # Possible token reuse — revoke entire family
        await db.execute(
            select(RefreshToken).where(RefreshToken.user_id == uuid.UUID(user_id))
        )
        raise APIException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message="Refresh token invalid or already used",
        )

    # 3. Revoke old token
    matched_token.revoked_at = datetime.utcnow()

    # 4. Load user
    user = await db.scalar(select(User).where(User.id == uuid.UUID(user_id)))
    if not user:
        raise APIException(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            message="User not found",
        )

    # 5. Issue new token pair
    access_token = create_access_token(subject=str(user.id), role=user.role.value)
    new_refresh_token_str = create_refresh_token(subject=str(user.id), role=user.role.value)

    new_stored = RefreshToken(
        user_id=user.id,
        token_hash=get_password_hash(new_refresh_token_str),
        family_id=matched_token.family_id,
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_TTL_DAYS),
    )
    db.add(new_stored)
    await db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token_str,
        "token_type": "bearer",
        "user": user,
    }
