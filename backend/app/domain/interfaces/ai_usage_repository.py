from abc import ABC, abstractmethod
from typing import Any


class AIUsageRepository(ABC):
    @abstractmethod
    def log_usage(self, actor_id: str, prompt_tokens: int, completion_tokens: int) -> None:
        ...

    @abstractmethod
    def get_usage_by_user(self, actor_id: str) -> list[dict[str, Any]]:
        ...
