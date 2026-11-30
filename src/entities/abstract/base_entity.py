from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from uuid import UUID, uuid4

@dataclass
class BaseEntity(ABC):
     _id: UUID = field(default_factory=uuid4, kw_only=True)
