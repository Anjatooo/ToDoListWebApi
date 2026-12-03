from src.entities.abstract.base_entity  import BaseEntity
from src.entities.strategy import strategies
from enum import Enum
from uuid import UUID

class TaskStatus(Enum):
    COMPLETED = 1
    NOT_COMPLETED = 2

class Task(BaseEntity):
    def __init__(self, *, name : str, description : str | None = None, id_category : UUID, id_user : UUID):
       super().__init__()
       self.name = name
       self.uuid_category = id_category
       self.uuid_user = id_user
       self.description : str | None = description
       self._status : TaskStatus = TaskStatus.NOT_COMPLETED

    @property
    def name(self) -> str:
        return self._name
    @name.setter
    def name(self, value : str) -> None:
        self._name = strategies.check_str(value)

    @property
    def uuid_category(self) -> UUID:
        return self._id_category

    @uuid_category.setter
    def uuid_category(self, valid_id : UUID) -> None:
        self._id_category = strategies.check_uuid(valid_id)

    @property
    def uuid_user(self) -> UUID:
        return self._id_user
    
    @uuid_user.setter
    def uuid_user(self, valid_id : UUID) -> None:
        self._id_user = strategies.check_uuid(valid_id)

    @property
    def description(self) -> str | None:
            return self._description
    @description.setter
    def description(self, value : str | None) -> None:
        if value is not None:
            self._description = strategies.check_str(value)
        else:
             self._description = None

    @property
    def status(self) -> TaskStatus:
        return self._status


    def task_is_completed(self) -> None:
        self._status = TaskStatus.COMPLETED






