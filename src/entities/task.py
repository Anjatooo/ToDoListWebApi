from src.entities.abstract.base_entity import BaseEntity
from src.entities.strategy import strategies
from enum import Enum
from uuid import UUID
from datetime import datetime


class TaskStatus(Enum):
    NOT_COMPLETED = 0
    COMPLETED = 1


class Task(BaseEntity):
    def __init__(
        self,
        *,
        _id: UUID | None = None,
        name: str,
        description: str | None = None,
        uuid_category: UUID,
        uuid_user: UUID,
        status: TaskStatus = TaskStatus.NOT_COMPLETED,
        priority: int = 0,
        due_date: datetime | None = None
    ):
        super().__init__(_id=_id)
        self.name = name
        self.uuid_category = uuid_category
        self.uuid_user = uuid_user
        self._description = description
        self._status = status
        self.priority = priority
        self.due_date = due_date

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = strategies.check_str(value)

    @property
    def uuid_category(self) -> UUID:
        return self._id_category

    @uuid_category.setter
    def uuid_category(self, valid_id: UUID) -> None:
        self._id_category = strategies.check_uuid(valid_id)

    @property
    def uuid_user(self) -> UUID:
        return self._id_user

    @uuid_user.setter
    def uuid_user(self, valid_id: UUID) -> None:
        self._id_user = strategies.check_uuid(valid_id)

    @property
    def description(self) -> str | None:
        return self._description

    @description.setter
    def description(self, value: str | None) -> None:
        if value is not None:
            self._description = strategies.check_str(value)
        else:
            self._description = None

    @property
    def status(self) -> TaskStatus:
        return self._status

    @property
    def priority(self) -> int:
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:
        if value not in (0, 1, 2):
            raise ValueError("Priority must be 0, 1, or 2")
        self._priority = value

    @property
    def due_date(self) -> datetime | None:
        return self._due_date

    @due_date.setter
    def due_date(self, value: datetime | None) -> None:
        self._due_date = value

    def task_is_completed(self) -> None:
        self._status = TaskStatus.COMPLETED
