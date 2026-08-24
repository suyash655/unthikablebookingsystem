from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.enums import UserRole

class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    role: UserRole = UserRole.customer

class UserRead(UserBase):
    id: UUID
    role: UserRole
    created_at: datetime
    
    model_config = {"from_attributes": True}
