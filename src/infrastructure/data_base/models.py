from sqlalchemy import create_engine, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from uuid import UUID

class Base(DeclarativeBase):
    pass

class UserBase(Base):
    __tablename__ = "user_account"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    login: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash : Mapped[str] = mapped_column(String(255))

class TaskBase(Base):
    __tablename__ = "task"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    uuid_category : Mapped[UUID] = mapped_column(ForeignKey("category.id"))
    name : Mapped[str] = mapped_column(String(100))
    description : Mapped[str | None] = mapped_column(String(200), nullable=True)
    status : Mapped[int] = mapped_column(default=0)

    category: Mapped["CategoryBase"] = relationship(back_populates="tasks", lazy="selectin")

class CategoryBase(Base):
    __tablename__ = "category"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(String(100))

    tasks: Mapped[list["TaskBase"]] = relationship(back_populates="category", lazy="selectin")

