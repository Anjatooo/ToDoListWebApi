from uuid import UUID
from sqlalchemy import delete, select, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.task import Task, TaskStatus
from src.infrastructure.data_base.models import TaskBase


class SqlAlchemyTaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _to_entity(self, orm_task: TaskBase) -> Task:
        return Task(
            _id=orm_task.id,
            uuid_user=orm_task.id_user,
            uuid_category=orm_task.id_category,
            name=orm_task.name,
            description=orm_task.description,
            status=TaskStatus(orm_task.status),
            priority=orm_task.priority,
            due_date=orm_task.due_date,
        )

    async def add(self, task: Task) -> None:
        orm_task = TaskBase(
            id=task.id,
            id_user=task.uuid_user,
            id_category=task.uuid_category,
            name=task.name,
            description=task.description,
            status=task._status.value,
            priority=task.priority,
            due_date=task.due_date,
        )
        self._session.add(orm_task)

    async def get_by_id(self, task_id: UUID) -> Task | None:
        orm_task = await self._session.get(TaskBase, task_id)
        return self._to_entity(orm_task) if orm_task else None

    async def get_all_by_user_id(self, uuid_user: UUID) -> list[Task]:
        stmt = select(TaskBase).where(TaskBase.id_user == uuid_user)
        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def get_by_name(self, uuid_user: UUID, task_name: str) -> Task | None:
        stmt = select(TaskBase).where(
            TaskBase.id_user == uuid_user,
            TaskBase.name == task_name,
        )
        orm_task = await self._session.scalar(stmt)
        return self._to_entity(orm_task) if orm_task else None

    async def update(self, update_info: Task) -> Task | None:
        orm_task = await self._session.get(TaskBase, update_info._id)
        if not orm_task:
            return None

        orm_task.id_category = update_info.uuid_category
        orm_task.name = update_info.name
        orm_task.description = update_info.description
        orm_task.status = update_info._status.value
        orm_task.priority = update_info.priority
        orm_task.due_date = update_info.due_date

        return self._to_entity(orm_task)

    async def search_by_status(self, uuid_user: UUID, status: TaskStatus) -> list[Task]:
        stmt = select(TaskBase).where(
            TaskBase.id_user == uuid_user,
            TaskBase.status == status.value,
        )
        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def search_by_category(
        self, uuid_user: UUID, category_id: UUID
    ) -> list[Task]:
        stmt = select(TaskBase).where(
            TaskBase.id_user == uuid_user,
            TaskBase.id_category == category_id,
        )
        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def delete(self, task_id: UUID) -> bool:
        stmt = delete(TaskBase).where(TaskBase.id == task_id)
        result = await self._session.execute(stmt)
        return result.rowcount > 0

    async def get_all_by_user_id(
        self, uuid_user: UUID, sort_by: str = "priority"
    ) -> list[Task]:
        stmt = select(TaskBase).where(TaskBase.id_user == uuid_user)

        if sort_by == "priority":
            stmt = stmt.order_by(desc(TaskBase.priority))
        elif sort_by == "due_date":
            stmt = stmt.order_by(asc(TaskBase.due_date))

        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def search_by_status(
        self, uuid_user: UUID, status: TaskStatus, sort_by: str = "priority"
    ) -> list[Task]:
        stmt = select(TaskBase).where(
            TaskBase.id_user == uuid_user,
            TaskBase.status == status.value,
        )

        if sort_by == "priority":
            stmt = stmt.order_by(desc(TaskBase.priority))
        elif sort_by == "due_date":
            stmt = stmt.order_by(asc(TaskBase.due_date))

        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def search_by_category(
        self, uuid_user: UUID, category_id: UUID, sort_by: str = "priority"
    ) -> list[Task]:
        stmt = select(TaskBase).where(
            TaskBase.id_user == uuid_user,
            TaskBase.id_category == category_id,
        )

        if sort_by == "priority":
            stmt = stmt.order_by(desc(TaskBase.priority))
        elif sort_by == "due_date":
            stmt = stmt.order_by(asc(TaskBase.due_date))

        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]
