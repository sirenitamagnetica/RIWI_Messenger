from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Optional


class TokenRepository(ABC):
    @abstractmethod
    def store_refresh_token(self, user_id: str, token_hash: str, expires_at: datetime) -> str:
        ...

    @abstractmethod
    def get_active_by_hash(self, token_hash: str) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def revoke(self, token_id: str) -> None:
        ...

    @abstractmethod
    def link_replacement(self, old_token_id: str, new_token_id: str) -> None:
        ...

    @abstractmethod
    def revoke_all_for_user(self, user_id: str) -> None:
        ...
