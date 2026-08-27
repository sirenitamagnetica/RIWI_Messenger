from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.use_cases.auth_use_cases import (
    LoginUseCase,
    LogoutUseCase,
    RefreshTokenUseCase,
)
from app.application.use_cases.channel_use_cases import (
    AddChannelMemberUseCase,
    ArchiveChannelUseCase,
    CreateChannelUseCase,
    DeleteChannelUseCase,
    GetUserConversationsUseCase,
    MarkChannelReadUseCase,
    SetChannelMutedUseCase,
)
from app.application.use_cases.copilot_use_cases import AskCopilotUseCase, GetAIUsageUseCase
from app.application.use_cases.message_use_cases import (
    DeleteMessageUseCase,
    EditMessageUseCase,
    GetChannelHistoryUseCase,
    SearchMessagesUseCase,
    SendMessageUseCase,
)
from app.application.use_cases.user_use_cases import (
    DeleteUserUseCase,
    GetUserProfileUseCase,
    ListUsersUseCase,
    UpdateUserProfileUseCase,
)
from app.infrastructure.ai.openai_provider import OpenAIChatProvider, OpenAIEmbeddingProvider
from app.infrastructure.auth.tokens import decode_access_token
from app.infrastructure.repositories.ai_usage_repository_pg import PgAIUsageRepository
from app.infrastructure.repositories.channel_repository_pg import PgChannelRepository
from app.infrastructure.repositories.message_repository_pg import PgMessageRepository
from app.infrastructure.repositories.token_repository_pg import PgTokenRepository
from app.infrastructure.repositories.user_repository_pg import PgUserRepository

# Repositorios como singletons de módulo: son stateless, cada llamada abre su
# propia transacción (ver db_transaction). Evita reconstruirlos por request.
_user_repo = PgUserRepository()
_channel_repo = PgChannelRepository()
_message_repo = PgMessageRepository()
_token_repo = PgTokenRepository()
_ai_usage_repo = PgAIUsageRepository()

# El proveedor de IA es intercambiable: basta con cambiar estas dos líneas por
# otra implementación de EmbeddingProvider/ChatProvider (domain/interfaces/ai_provider.py).
_embedding_provider = OpenAIEmbeddingProvider()
_chat_provider = OpenAIChatProvider()


def get_login_use_case() -> LoginUseCase:
    return LoginUseCase(_user_repo, _token_repo)


def get_refresh_use_case() -> RefreshTokenUseCase:
    return RefreshTokenUseCase(_user_repo, _token_repo)


def get_logout_use_case() -> LogoutUseCase:
    return LogoutUseCase(_token_repo)


def get_send_message_use_case() -> SendMessageUseCase:
    return SendMessageUseCase(_message_repo, _embedding_provider)


def get_edit_message_use_case() -> EditMessageUseCase:
    return EditMessageUseCase(_message_repo, _embedding_provider)


def get_delete_message_use_case() -> DeleteMessageUseCase:
    return DeleteMessageUseCase(_message_repo)


def get_channel_history_use_case() -> GetChannelHistoryUseCase:
    return GetChannelHistoryUseCase(_message_repo)


def get_search_messages_use_case() -> SearchMessagesUseCase:
    return SearchMessagesUseCase(_message_repo)


def get_create_channel_use_case() -> CreateChannelUseCase:
    return CreateChannelUseCase(_channel_repo)


def get_add_channel_member_use_case() -> AddChannelMemberUseCase:
    return AddChannelMemberUseCase(_channel_repo)


def get_user_conversations_use_case() -> GetUserConversationsUseCase:
    return GetUserConversationsUseCase(_channel_repo)


def get_mark_channel_read_use_case() -> MarkChannelReadUseCase:
    return MarkChannelReadUseCase(_channel_repo)


def get_archive_channel_use_case() -> ArchiveChannelUseCase:
    return ArchiveChannelUseCase(_channel_repo)


def get_set_channel_muted_use_case() -> SetChannelMutedUseCase:
    return SetChannelMutedUseCase(_channel_repo)


def get_delete_channel_use_case() -> DeleteChannelUseCase:
    return DeleteChannelUseCase(_channel_repo)


def get_list_users_use_case() -> ListUsersUseCase:
    return ListUsersUseCase(_user_repo)


def get_user_profile_use_case() -> GetUserProfileUseCase:
    return GetUserProfileUseCase(_user_repo)


def get_update_user_profile_use_case() -> UpdateUserProfileUseCase:
    return UpdateUserProfileUseCase(_user_repo)


def get_delete_user_use_case() -> DeleteUserUseCase:
    return DeleteUserUseCase(_user_repo)


def get_ask_copilot_use_case() -> AskCopilotUseCase:
    return AskCopilotUseCase(
        _message_repo, _user_repo, _channel_repo, _embedding_provider, _chat_provider, _ai_usage_repo
    )


def get_ai_usage_use_case() -> GetAIUsageUseCase:
    return GetAIUsageUseCase(_ai_usage_repo)


@dataclass(frozen=True)
class CurrentActor:
    id: str
    role: str


class _Bearer401(HTTPBearer):
    """HTTPBearer devuelve 403 cuando falta el header o está mal formado, y 401
    solo cuando el JWT en sí es inválido — inconsistente. Normalizamos todo a
    401 Unauthorized (con WWW-Authenticate), que es el código correcto para
    "no autenticado" en cualquiera de los dos casos."""

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials:
        try:
            return await super().__call__(request)
        except HTTPException as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=exc.detail,
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc


_bearer_scheme = _Bearer401()


def get_current_actor(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> CurrentActor:
    """El actor SIEMPRE sale del JWT validado, nunca del cuerpo de la petición."""
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tipo de token inválido")

    return CurrentActor(id=payload["sub"], role=payload.get("role", "MEMBER"))
