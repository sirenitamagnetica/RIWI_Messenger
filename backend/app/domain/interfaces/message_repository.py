from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Optional

from app.domain.entities.message import Message


class MessageRepository(ABC):
    @abstractmethod
    def send(self, actor_id: str, channel_id: str, content: str) -> Message:
        ...

    @abstractmethod
    def edit(self, actor_id: str, message_id: str, new_content: str) -> Message:
        ...

    @abstractmethod
    def delete(self, actor_id: str, message_id: str) -> Message:
        ...

    @abstractmethod
    def get_channel_history(
        self,
        actor_id: str,
        channel_id: str,
        cursor_created_at: Optional[datetime],
        cursor_message_id: Optional[str],
        limit: int,
    ) -> list[Message]:
        ...

    @abstractmethod
    def search(self, actor_id: str, search_term: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def set_embedding(self, actor_id: str, message_id: str, embedding: list[float]) -> None:
        ...

    @abstractmethod
    def retrieve_context_for_copilot(
        self, actor_id: str, query_embedding: list[float], top_k: int
    ) -> list[dict[str, Any]]:
        ...
