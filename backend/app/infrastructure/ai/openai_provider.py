from typing import Any

from openai import OpenAI

from app.config import settings
from app.domain.interfaces.ai_provider import ChatProvider, EmbeddingProvider


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """Implementación concreta de EmbeddingProvider usando el SDK de OpenAI. La
    capa de aplicación depende de la interfaz (domain/interfaces/ai_provider.py),
    no de esta clase, así que cambiar de proveedor no toca los casos de uso."""

    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.openai_api_key)

    def embed(self, text: str) -> list[float]:
        response = self._client.embeddings.create(
            model=settings.openai_embedding_model,
            input=text,
        )
        return response.data[0].embedding


class OpenAIChatProvider(ChatProvider):
    def __init__(self) -> None:
        self._client = OpenAI(api_key=settings.openai_api_key)

    def complete(self, system_prompt: str, messages: list[dict[str, Any]]) -> dict[str, Any]:
        response = self._client.chat.completions.create(
            model=settings.openai_chat_model,
            messages=[{"role": "system", "content": system_prompt}, *messages],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        choice = response.choices[0]
        usage = response.usage
        return {
            "content": choice.message.content,
            "prompt_tokens": usage.prompt_tokens if usage else 0,
            "completion_tokens": usage.completion_tokens if usage else 0,
        }
