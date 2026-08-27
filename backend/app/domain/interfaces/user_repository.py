from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        ...

    @abstractmethod
    def get_profile(self, actor_id: str, user_id: str) -> Optional[User]:
        ...

    @abstractmethod
    def update_profile(self, actor_id: str, user_id: str, full_name: str) -> None:
        ...

    @abstractmethod
    def delete(self, actor_id: str, user_id: str) -> None:
        ...

    @abstractmethod
    def list_all(self, actor_id: str) -> list[User]:
        ...
