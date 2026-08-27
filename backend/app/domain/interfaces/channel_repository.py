from abc import ABC, abstractmethod
from typing import Any

from app.domain.entities.channel import Channel


class ChannelRepository(ABC):
    @abstractmethod
    def create(self, actor_id: str, name: str, is_private: bool) -> Channel:
        ...

    @abstractmethod
    def add_member(self, actor_id: str, channel_id: str, user_id: str) -> None:
        ...

    @abstractmethod
    def get_user_conversations(self, actor_id: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def is_member(self, actor_id: str, channel_id: str) -> bool:
        ...

    @abstractmethod
    def mark_channel_read(self, actor_id: str, channel_id: str) -> None:
        ...

    @abstractmethod
    def archive(self, actor_id: str, channel_id: str, archived: bool) -> None:
        ...

    @abstractmethod
    def set_muted(self, actor_id: str, channel_id: str, muted: bool) -> None:
        ...

    @abstractmethod
    def delete(self, actor_id: str, channel_id: str) -> None:
        ...
