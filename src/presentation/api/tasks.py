
from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from src.application.interfaces.unit_of_work import AbstractUnitOfWork
from src.presentation.dependencies import get_uow
from src.presentation.schemas.task import TaskCreate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task_data: TaskCreate, 
    uow: AbstractUnitOfWork = Depends(get_uow)
):
    raise HTTPException(status_code=501, detail="Требуется авторизация. Реализуем на следующем этапе.")

@router.get("/", response_model=list[TaskResponse])
async def get_tasks(uow: AbstractUnitOfWork = Depends(get_uow)):
    raise HTTPException(status_code=501, detail="Требуется авторизация.")