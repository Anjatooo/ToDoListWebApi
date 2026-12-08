from src.entities.abstract.base_entity import BaseEntity
from src.entities.strategy import strategies
from uuid import UUID


class Category(BaseEntity):

    def __init__(self, *, _id: UUID | None = None, name : str, uuid_user : UUID):
        super().__init__(_id=_id)  
        self.name = name
        self.uuid_user = uuid_user
        ##self._list_task : list[UUID] = []

    @property
    def name(self) -> str:
        return self._name
    @name.setter
    def name(self, value : str) -> None:
        self._name = strategies.check_str(value)

 #   @property
 #   def list_task(self) -> tuple[UUID, ...]:
 #       return tuple(self._list_task)

    @property
    def uuid_user(self) -> UUID:
        return self._id_user
        
    @uuid_user.setter
    def uuid_user(self, valid_id : UUID) -> None:
        self._id_user = strategies.check_uuid(valid_id)

#    def add_task_in_category(self, uuid_value : UUID) -> bool:
#
#         valid_id = strategies.check_uuid(uuid_value)
#
#        if(valid_id not in self._list_task):
#            self._list_task.append(valid_id)
#            return True
#        return False
