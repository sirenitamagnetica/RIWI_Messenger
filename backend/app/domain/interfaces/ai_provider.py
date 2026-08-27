from abc import ABC, abstractmethod
from typing import Any


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]:
        ...


class ChatProvider(ABC):
    """Interfaz que cualquier proveedor de LLM (OpenAI u otro) debe implementar,
    para que el proveedor de IA sea intercambiable sin tocar los casos de uso."""

    @abstractmethod
    def complete(self, system_prompt: str, messages: list[dict[str, Any]]) -> dict[str, Any]:
        ...
