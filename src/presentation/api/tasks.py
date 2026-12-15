from fastapi import APIRouter, Depends, HTTPException, status, Query
from uuid import UUID
from typing import Optional, Literal

from src.application.interfaces.unit_of_work import AbstractUnitOfWork
from src.presentation.dependencies import get_uow, get_cache
from src.presentation.schemas.task import TaskCreate, TaskResponse
from src.presentation.core.security import get_current_user
from src.entities.user import User
from src.entities.task import Task, TaskStatus
from src.infrastructure.cache.redis_cache import RedisCache

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
    cache: RedisCache = Depends(get_cache),
):
    """Создание новой задачи"""
    category = await uow.categories.get_by_id(task_data.id_category)
    if not category or category.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена"
        )

    task = Task(
        name=task_data.name,
        description=task_data.description,
        uuid_category=task_data.id_category,
        uuid_user=current_user._id,
        priority=task_data.priority,
        due_date=task_data.due_date,
    )

    await uow.tasks.add(task)
    await uow.commit()

    await cache.invalidate_tasks(current_user._id) 

    return task


@router.get("/", response_model=list[TaskResponse])
async def get_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status_filter: Optional[int] = Query(None, alias="status"),
    category_id: Optional[UUID] = Query(None),
    sort_by: Literal["priority", "due_date"] = Query("priority"),
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
    cache: RedisCache = Depends(get_cache)
):
    """Получить задачи с кэшированием"""
 
    if status_filter is None and category_id is None:
        cached = await cache.get_tasks(current_user._id)
        if cached is not None:
            return cached[skip:skip + limit]
    
    if status_filter is not None:
        tasks = await uow.tasks.search_by_status(current_user._id, TaskStatus(status_filter), sort_by)
    elif category_id is not None:
        tasks = await uow.tasks.search_by_category(current_user._id, category_id, sort_by)
    else:
        tasks = await uow.tasks.get_all_by_user_id(current_user._id, sort_by)
    

    tasks_dicts = [TaskResponse.model_validate(task).model_dump() for task in tasks]
    
    if status_filter is None and category_id is None:
        await cache.set_tasks(current_user._id, tasks_dicts)
    
    return tasks[skip:skip + limit]


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_by_id(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
):
    """Получить задачу по ID"""
    task = await uow.tasks.get_by_id(task_id)
    if not task or task.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
):
    """Обновить задачу"""
    task = await uow.tasks.get_by_id(task_id)
    if not task or task.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )

    category = await uow.categories.get_by_id(task_data.id_category)
    if not category or category.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена"
        )

    task.name = task_data.name
    task.description = task_data.description
    task.uuid_category = task_data.id_category
    task.priority = task_data.priority
    task.due_date = task_data.due_date

    updated = await uow.tasks.update(task)
    await uow.commit()

    return updated


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
):
    """Удалить задачу"""
    task = await uow.tasks.get_by_id(task_id)
    if not task or task.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )

    await uow.tasks.delete(task_id)
    await uow.commit()


@router.patch("/{task_id}/status", response_model=TaskResponse)
async def change_task_status(
    task_id: UUID,
    new_status: int = Query(
        ..., ge=0, le=1, description="0 = не выполнено, 1 = выполнено"
    ),
    current_user: User = Depends(get_current_user),
    uow: AbstractUnitOfWork = Depends(get_uow),
):
    """Отметить задачу выполненной / вернуть в работу"""
    task = await uow.tasks.get_by_id(task_id)
    if not task or task.uuid_user != current_user._id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )

    if new_status == TaskStatus.COMPLETED.value:
        task.task_is_completed()
    else:
        task._status = TaskStatus.NOT_COMPLETED

    updated = await uow.tasks.update(task)
    await uow.commit()

    return updated
