from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from src.entities.user import User
from src.infrastructure.data_base.models import UserBase 
from uuid import UUID

class SqlAlchemyUserRepository():
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _to_entity(self, orm_user: UserBase) -> User:
        return User(
            _id=orm_user.id,
            first_name=orm_user.first_name,
            last_name=orm_user.last_name,
            login=orm_user.login,
            password_hash=orm_user.password_hash,
        )
    
    async def add(self, user: User) -> None:
        orm_user = UserBase(
            id=user._id,
            first_name=user.first_name,
            last_name=user.last_name,
            login=user.login,
            password_hash=user._password_hash,
        )
        self._session.add(orm_user)


    async def get_by_id(self, user_id: UUID) -> User | None: 
        orm_user = await self._session.get(UserBase, user_id)
        return self._to_entity(orm_user) if orm_user else None

    async def get_all(self) -> list[User]:
        stmt = select(UserBase)
        result  = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]
    
    async def get_by_login(self, user_login: str) -> User | None: 
        stmt = select(UserBase).where(UserBase.login == user_login)
        orm_user = await self._session.scalar(stmt)
        return self._to_entity(orm_user) if orm_user else None
    
    async def update(self, update_info : User) -> User | None: 
        orm_user = await self._session.get(UserBase, update_info._id)
        if not orm_user:
            return None

        orm_user.first_name = update_info.first_name
        orm_user.last_name = update_info.last_name
        orm_user.login = update_info.login
        orm_user.password_hash = update_info._password_hash

        return self._to_entity(orm_user)
    
    async def delete(self, user_id: UUID) -> bool: 
        stmt = delete(UserBase).where(UserBase.id == user_id)
        result = await self._session.execute(stmt)

        return result.rowcount > 0