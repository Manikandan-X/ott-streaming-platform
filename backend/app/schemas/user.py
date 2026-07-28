from datetime import datetime

from pydantic import EmailStr, Field

from app.constants.enums import UserRole
from app.schemas.base_schema import BaseSchema


class UserCreate(BaseSchema):
    full_name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseSchema):
    email: EmailStr
    password: str


class UserResponse(BaseSchema):
    id: int
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime


class Token(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str
    
class RefreshTokenRequest(BaseSchema):
    refresh_token: str


class TokenPayload(BaseSchema):
    sub: str
    
class ChangePasswordRequest(BaseSchema):
    current_password: str = Field(..., min_length=8, max_length=100)
    new_password: str = Field(..., min_length=8, max_length=100)