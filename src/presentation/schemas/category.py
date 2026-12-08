from pydantic import BaseModel, Field
from uuid import UUID

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

class CategoryResponse(BaseModel):
    id: UUID
    name: str
    uuid_user: UUID
    
    class Config:
        from_attributes = True