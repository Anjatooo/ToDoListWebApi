from dataclasses import dataclass, field
from abc import ABC
from uuid import UUID, uuid4


@dataclass
class BaseEntity(ABC):
    _id: UUID = field(default=None, kw_only=True)

    def __post_init__(self):
        if self._id is None:
            self._id = uuid4()

    @property
    def id(self) -> UUID:
        return self._id
