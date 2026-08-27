from dataclasses import dataclass
from datetime import datetime, timezone

from app.domain.entities.user import User
from app.domain.errors import NotAuthenticatedError
from app.domain.interfaces.token_repository import TokenRepository
from app.domain.interfaces.user_repository import UserRepository
from app.infrastructure.auth.password_hasher import verify_password
from app.infrastructure.auth.tokens import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
)


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str
    user: User


class LoginUseCase:
    def __init__(self, user_repo: UserRepository, token_repo: TokenRepository):
        self._user_repo = user_repo
        self._token_repo = token_repo

    def execute(self, email: str, password: str) -> TokenPair:
        user = self._user_repo.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise NotAuthenticatedError("Credenciales inválidas")

        # Un único refresh token activo por usuario (índice único parcial en DB):
        # revocamos cualquier sesión previa antes de emitir una nueva.
        self._token_repo.revoke_all_for_user(user.id)

        access_token = create_access_token(user.id, user.role)
        raw_refresh, refresh_hash, expires_at = generate_refresh_token()
        self._token_repo.store_refresh_token(user.id, refresh_hash, expires_at)

        return TokenPair(access_token=access_token, refresh_token=raw_refresh, user=user)


class RefreshTokenUseCase:
    def __init__(self, user_repo: UserRepository, token_repo: TokenRepository):
        self._user_repo = user_repo
        self._token_repo = token_repo

    def execute(self, raw_refresh_token: str) -> TokenPair:
        token_hash = hash_refresh_token(raw_refresh_token)
        stored = self._token_repo.get_active_by_hash(token_hash)

        if stored is None or stored["rw_revoked_at"] is not None:
            raise NotAuthenticatedError("Refresh token inválido o revocado")

        expires_at = stored["rw_expires_at"]
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < datetime.now(timezone.utc):
            raise NotAuthenticatedError("Refresh token expirado")

        user_id = str(stored["rw_user_id"])
        user = self._user_repo.get_profile(user_id, user_id)
        if user is None:
            raise NotAuthenticatedError("Usuario no encontrado")

        old_token_id = str(stored["rw_token_id"])
        # Revocar primero: el índice único parcial solo permite un token activo
        # por usuario, así que no se puede insertar el nuevo antes de liberar el
        # viejo.
        self._token_repo.revoke(old_token_id)

        new_access_token = create_access_token(user_id, user.role)
        raw_new_refresh, new_refresh_hash, new_expires_at = generate_refresh_token()
        new_token_id = self._token_repo.store_refresh_token(user_id, new_refresh_hash, new_expires_at)
        self._token_repo.link_replacement(old_token_id, new_token_id)

        return TokenPair(access_token=new_access_token, refresh_token=raw_new_refresh, user=user)


class LogoutUseCase:
    def __init__(self, token_repo: TokenRepository):
        self._token_repo = token_repo

    def execute(self, user_id: str) -> None:
        self._token_repo.revoke_all_for_user(user_id)
