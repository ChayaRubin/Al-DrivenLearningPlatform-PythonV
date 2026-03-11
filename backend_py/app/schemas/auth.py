from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.models.role import Role


class AuthBase(BaseModel):
    name: str
    phone: str


class RegisterRequest(AuthBase):
    pass


class LoginRequest(AuthBase):
    pass


class UserPublic(BaseModel):
    id: str
    name: str
    phone: str
    role: Role
    createdAt: datetime


class AuthData(BaseModel):
    user: UserPublic
    token: str


class AuthResponse(BaseModel):
    data: AuthData


class ErrorResponse(BaseModel):
    error: str
    code: Literal["UNAUTHORIZED"]

