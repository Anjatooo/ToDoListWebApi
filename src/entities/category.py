from src.entities.abstract.base_entity import BaseEntity
from src.entities.strategy import strategies
from uuid import UUID


class Category(BaseEntity):

    def __init__(self, *, _id: UUID | None = None, name: str, uuid_user: UUID):
        super().__init__(_id=_id)
        self.name = name
        self.uuid_user = uuid_user

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = strategies.check_str(value)

    @property
    def uuid_user(self) -> UUID:
        return self._id_user

    @uuid_user.setter
    def uuid_user(self, valid_id: UUID) -> None:
        self._id_user = strategies.check_uuid(valid_id)

