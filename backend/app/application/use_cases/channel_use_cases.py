from typing import Any

from app.domain.entities.channel import Channel
from app.domain.errors import PermissionDeniedError, ValidationError
from app.domain.interfaces.channel_repository import ChannelRepository


class CreateChannelUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, name: str, is_private: bool) -> Channel:
        if not name or not name.strip():
            raise ValidationError("El nombre del canal no puede estar vacío")
        return self._channel_repo.create(actor_id, name.strip(), is_private)


class AddChannelMemberUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, channel_id: str, new_member_id: str) -> None:
        if not self._channel_repo.is_member(actor_id, channel_id):
            raise PermissionDeniedError("Solo un miembro del canal puede agregar nuevos miembros")
        self._channel_repo.add_member(actor_id, channel_id, new_member_id)


class MarkChannelReadUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, channel_id: str) -> None:
        if not self._channel_repo.is_member(actor_id, channel_id):
            raise PermissionDeniedError("El usuario no es miembro del canal")
        self._channel_repo.mark_channel_read(actor_id, channel_id)


class GetUserConversationsUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str) -> list[dict[str, Any]]:
        return self._channel_repo.get_user_conversations(actor_id)


class ArchiveChannelUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, channel_id: str, archived: bool) -> None:
        if not self._channel_repo.is_member(actor_id, channel_id):
            raise PermissionDeniedError("Solo un miembro del canal puede archivarlo")
        self._channel_repo.archive(actor_id, channel_id, archived)


class SetChannelMutedUseCase:
    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, channel_id: str, muted: bool) -> None:
        if not self._channel_repo.is_member(actor_id, channel_id):
            raise PermissionDeniedError("Solo un miembro del canal puede silenciarlo")
        self._channel_repo.set_muted(actor_id, channel_id, muted)


class DeleteChannelUseCase:
    """La validación de que el actor sea ADMIN, y de que el canal no tenga
    mensajes, vive en la base de datos (rw_fn_delete_channel + FK RESTRICT)."""

    def __init__(self, channel_repo: ChannelRepository):
        self._channel_repo = channel_repo

    def execute(self, actor_id: str, channel_id: str) -> None:
        self._channel_repo.delete(actor_id, channel_id)
