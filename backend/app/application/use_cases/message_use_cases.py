import logging
from datetime import datetime
from typing import Any, Optional

from app.domain.entities.message import Message
from app.domain.errors import ValidationError
from app.domain.interfaces.ai_provider import EmbeddingProvider
from app.domain.interfaces.message_repository import MessageRepository

DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100

logger = logging.getLogger("app.messages")


def _embed_best_effort(
    message_repo: MessageRepository,
    embedding_provider: Optional[EmbeddingProvider],
    actor_id: str,
    message: Message,
) -> None:
    """Genera y guarda el embedding del mensaje para el copiloto RAG. Es
    best-effort: si el proveedor de IA falla, el mensaje ya se envió/editó
    correctamente y no debe fallar por esto (solo quedará sin embedding hasta
    el próximo intento)."""
    if embedding_provider is None:
        return
    try:
        embedding = embedding_provider.embed(message.content)
        message_repo.set_embedding(actor_id, message.id, embedding)
    except Exception:
        logger.exception("No se pudo generar el embedding del mensaje %s", message.id)


class SendMessageUseCase:
    def __init__(self, message_repo: MessageRepository, embedding_provider: Optional[EmbeddingProvider] = None):
        self._message_repo = message_repo
        self._embedding_provider = embedding_provider

    def execute(self, actor_id: str, channel_id: str, content: str) -> Message:
        if not content or not content.strip():
            raise ValidationError("El contenido del mensaje no puede estar vacío")
        message = self._message_repo.send(actor_id, channel_id, content.strip())
        _embed_best_effort(self._message_repo, self._embedding_provider, actor_id, message)
        return message


class EditMessageUseCase:
    def __init__(self, message_repo: MessageRepository, embedding_provider: Optional[EmbeddingProvider] = None):
        self._message_repo = message_repo
        self._embedding_provider = embedding_provider

    def execute(self, actor_id: str, message_id: str, new_content: str) -> Message:
        if not new_content or not new_content.strip():
            raise ValidationError("El contenido del mensaje no puede estar vacío")
        message = self._message_repo.edit(actor_id, message_id, new_content.strip())
        _embed_best_effort(self._message_repo, self._embedding_provider, actor_id, message)
        return message


class DeleteMessageUseCase:
    def __init__(self, message_repo: MessageRepository):
        self._message_repo = message_repo

    def execute(self, actor_id: str, message_id: str) -> Message:
        return self._message_repo.delete(actor_id, message_id)


class GetChannelHistoryUseCase:
    def __init__(self, message_repo: MessageRepository):
        self._message_repo = message_repo

    def execute(
        self,
        actor_id: str,
        channel_id: str,
        cursor_created_at: Optional[datetime],
        cursor_message_id: Optional[str],
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[Message]:
        limit = max(1, min(limit, MAX_PAGE_SIZE))
        return self._message_repo.get_channel_history(
            actor_id, channel_id, cursor_created_at, cursor_message_id, limit
        )


class SearchMessagesUseCase:
    def __init__(self, message_repo: MessageRepository):
        self._message_repo = message_repo

    def execute(self, actor_id: str, search_term: str) -> list[dict[str, Any]]:
        if not search_term or not search_term.strip():
            raise ValidationError("El término de búsqueda no puede estar vacío")
        return self._message_repo.search(actor_id, search_term.strip())
