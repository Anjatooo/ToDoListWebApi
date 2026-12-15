from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime


class UserCreate(BaseModel):
    first_name: str = Field(
        ..., min_length=2, max_length=100, description="Имя пользователя"
    )
    last_name: str = Field(
        ..., min_length=2, max_length=100, description="Фамилия пользователя"
    )
    login: str = Field(..., min_length=3, max_length=50, description="Логин")
    password: str = Field(..., min_length=6, description="Пароль")


class UserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    login: str
