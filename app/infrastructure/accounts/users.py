from datetime import datetime
from uuid import UUID

from sqlalchemy import Enum, String, null
from sqlalchemy.orm import Mapped, mapped_column

from app.application.accounts.role import RoleUser
from app.domain.accounts.entities.users import UserEntity
from app.infrastructure.database import Base


class User(Base):
    __tablename__ = 'users'
    id: Mapped[UUID] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(155), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[RoleUser] = mapped_column(Enum(RoleUser), default=RoleUser.COMMON)
    active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default_factory=datetime.now)

    def to_entity(self) -> UserEntity:
        return UserEntity(
            id=self.id,
            name=self.name,
            email=self.email,
            password=self.password,
            role=self.role,
            active=self.active,
            created_at=self.created_at
        )
    
    @staticmethod
    def from_entity(user: UserEntity) -> 'User':
        return User(
            id=user.id,
            name=user.name,
            email=user.email,
            password=user.password,
            role=user.role,
            active=user.active,
            created_at=user.created_at
        )
    