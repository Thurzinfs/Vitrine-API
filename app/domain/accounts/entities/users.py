from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.application.accounts.role import RoleUser
from app.domain.accounts.exceptions.field_required import (
    FieldRequiredException,
)


@dataclass
class UserEntity:
    id: UUID = field(default_factory=uuid4)
    name: str = field(default='')
    email: str = field(default='')
    password: str = field(default='')
    role: RoleUser = field(default=RoleUser.COMMON)
    active: bool = field(default=True)
    created_at: datetime = field(default_factory=datetime.now)

    def change_active(self) -> None:
        self.active = not (self.active)

    def change_name(self, name: str) -> None:
        if not name:
            raise FieldRequiredException

        self.name = name
