from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta
from src.application.interfaces.unit_of_work import AbstractUnitOfWork
from fastapi.security import OAuth2PasswordRequestForm
from src.presentation.dependencies import get_uow
from src.presentation.schemas.auth import UserRegister, UserLogin, Token
from src.presentation.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from src.entities.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=201)
async def register(user_data: UserRegister, uow: AbstractUnitOfWork = Depends(get_uow)):
    """Регистрация нового пользователя"""
    existing_user = await uow.users.get_by_login(user_data.login)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким логином уже существует"
        )
    
    user = User(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        login=user_data.login,
        password_hash=get_password_hash(user_data.password)
    )
    
    await uow.users.add(user)
    await uow.commit()
    
    return {"message": "Пользователь успешно зарегистрирован"}

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  #
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Авторизация пользователя и получение токена"""
    # Ищем пользователя по логину (username в form_data)
    user = await uow.users.get_by_login(form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Проверяем пароль
    if not verify_password(form_data.password, user._password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Создаем токен
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user._id)}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}