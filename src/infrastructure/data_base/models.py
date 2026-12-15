from sqlalchemy import create_engine, ForeignKey, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from uuid import UUID
from datetime import datetime


class Base(DeclarativeBase):
    pass


class UserBase(Base):
    __tablename__ = "user_account"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    login: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    tasks: Mapped[list["TaskBase"]] = relationship(
        back_populates="user", lazy="selectin"
    )
    categories: Mapped[list["CategoryBase"]] = relationship(
        back_populates="user", lazy="selectin"
    )


class TaskBase(Base):
    __tablename__ = "task"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    id_category: Mapped[UUID] = mapped_column(ForeignKey("category.id"))
    id_user: Mapped[UUID] = mapped_column(ForeignKey("user_account.id"))
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    status: Mapped[int] = mapped_column(default=0)
    priority: Mapped[int] = mapped_column(default=0)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    category: Mapped["CategoryBase"] = relationship(
        back_populates="tasks", lazy="selectin"
    )
    user: Mapped["UserBase"] = relationship(back_populates="tasks", lazy="selectin")


class CategoryBase(Base):
    __tablename__ = "category"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    id_user: Mapped[UUID] = mapped_column(ForeignKey("user_account.id"))
    name: Mapped[str] = mapped_column(String(100))

    tasks: Mapped[list["TaskBase"]] = relationship(
        back_populates="category", lazy="selectin"
    )
    user: Mapped["UserBase"] = relationship(
        back_populates="categories", lazy="selectin"
    )
