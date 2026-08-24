from pydantic import BaseModel
from typing import Optional
from app.schemas.user import UserRead

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserRead

class TokenPayload(BaseModel):
    sub: str
    role: str
    exp: Optional[int] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str
