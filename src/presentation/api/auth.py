from jose import JWTError, jwt
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta
from src.application.interfaces.unit_of_work import AbstractUnitOfWork
from fastapi.security import OAuth2PasswordRequestForm
from src.presentation.dependencies import get_uow
from src.presentation.schemas.auth import UserRegister, UserLogin, Token, ChangePassword
from src.presentation.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    SECRET_KEY,   
    ALGORITHM, 
    get_current_user,
    create_refresh_token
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
    form_data: OAuth2PasswordRequestForm = Depends(),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Авторизация пользователя и получение токенов"""
    user = await uow.users.get_by_login(form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(form_data.password, user._password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Создаём access и refresh токены
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user._id)}, expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user._id)}, expires_delta=timedelta(days=7)
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Смена пароля текущего пользователя"""
    if not verify_password(password_data.old_password, current_user._password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный старый пароль"
        )

    new_password_hash = get_password_hash(password_data.new_password)
    current_user._password_hash = new_password_hash

    await uow.users.update(current_user)
    await uow.commit()

    return {"message": "Пароль успешно изменён"}


from src.presentation.core.security import create_refresh_token

@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: dict,
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Обновление access токена по refresh токену"""
    refresh_token_str = refresh_data.get("refresh_token")
    if not refresh_token_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token не предоставлен"
        )
    
    try:
        payload = jwt.decode(refresh_token_str, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        if token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Неверный тип токена"
            )
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Неверный refresh token"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный refresh token"
        )
    
    # Проверяем, что пользователь существует
    user = await uow.users.get_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Создаём новые токены
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    new_access_token = create_access_token(
        data={"sub": str(user._id)}, expires_delta=access_token_expires
    )
    new_refresh_token = create_refresh_token(
        data={"sub": str(user._id)}, expires_delta=timedelta(days=7)
    )
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }