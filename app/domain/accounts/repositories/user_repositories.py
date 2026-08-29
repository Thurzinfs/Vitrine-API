from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from app.domain.accounts.entities.users import UserEntity


class IUserRepositories(ABC):
    @abstractmethod
    def save(self, user: UserEntity) -> UserEntity:
        ...

    @abstractmethod
    def find_by_id(self, id: UUID) -> UserEntity | None:
        ...

    @abstractmethod
    def find_by_email(self, email: str) -> UserEntity | None:
        ...

    @abstractmethod
    def list_by_role(self, role: str) -> List[UserEntity]:
        ...
