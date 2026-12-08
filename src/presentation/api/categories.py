from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID

from src.application.interfaces.unit_of_work import AbstractUnitOfWork
from src.presentation.dependencies import get_uow
from src.presentation.schemas.category import CategoryCreate, CategoryResponse
from src.presentation.core.security import get_current_user
from src.entities.user import User
from src.entities.category import Category

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/", response_model=CategoryResponse, status_code=201)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Создание новой категории для текущего пользователя"""
    existing = await uow.categories.get_by_name(current_user._id, category_data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория с таким именем уже существует"
        )

    category = Category(
        name=category_data.name,
        uuid_user=current_user._id
    )

    await uow.categories.add(category)
    await uow.commit()

    return category


@router.get("/", response_model=list[CategoryResponse])
async def get_all_categories(
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Получить все категории текущего пользователя"""
    categories = await uow.categories.get_all_by_user_id(current_user._id)
    return categories


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category_by_id(
    category_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Получить категорию по ID (только если она принадлежит текущему пользователю)"""
    category = await uow.categories.get_by_id(category_id)
    if not category or category.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: UUID,
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Обновить название категории"""
    category = await uow.categories.get_by_id(category_id)
    if not category or category.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )

    existing = await uow.categories.get_by_name(current_user._id, category_data.name)
    if existing and existing._id != category_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория с таким именем уже существует"
        )

    category.name = category_data.name
    updated = await uow.categories.update(category)
    await uow.commit()

    return updated


@router.delete("/{category_id}", status_code=204)
async def delete_category(
    category_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    """Удалить категорию (только если она принадлежит текущему пользователю)"""
    category = await uow.categories.get_by_id(category_id)
    if not category or category.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )

    await uow.categories.delete(category_id)
    await uow.commit()