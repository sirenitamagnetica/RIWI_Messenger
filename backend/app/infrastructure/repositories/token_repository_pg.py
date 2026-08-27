from datetime import datetime
from typing import Any, Optional

from app.domain.interfaces.token_repository import TokenRepository
from app.infrastructure.database.connection import db_transaction


class PgTokenRepository(TokenRepository):
    def store_refresh_token(self, user_id: str, token_hash: str, expires_at: datetime) -> str:
        with db_transaction(actor_id=user_id) as cur:
            cur.execute(
                "INSERT INTO rw_refresh_tokens (rw_user_id, rw_token_hash, rw_expires_at) "
                "VALUES (%s, %s, %s) RETURNING rw_token_id",
                (user_id, token_hash, expires_at),
            )
            row = cur.fetchone()
        return str(row["rw_token_id"])

    def get_active_by_hash(self, token_hash: str) -> Optional[dict[str, Any]]:
        with db_transaction(actor_id=None) as cur:
            cur.execute(
                "SELECT rw_token_id, rw_user_id, rw_expires_at, rw_revoked_at "
                "FROM rw_refresh_tokens WHERE rw_token_hash = %s",
                (token_hash,),
            )
            row = cur.fetchone()
        return row

    def revoke(self, token_id: str) -> None:
        with db_transaction(actor_id=None) as cur:
            cur.execute(
                "UPDATE rw_refresh_tokens SET rw_revoked_at = now() "
                "WHERE rw_token_id = %s AND rw_revoked_at IS NULL",
                (token_id,),
            )

    def link_replacement(self, old_token_id: str, new_token_id: str) -> None:
        with db_transaction(actor_id=None) as cur:
            cur.execute(
                "UPDATE rw_refresh_tokens SET rw_replaced_by_token_id = %s WHERE rw_token_id = %s",
                (new_token_id, old_token_id),
            )

    def revoke_all_for_user(self, user_id: str) -> None:
        with db_transaction(actor_id=user_id) as cur:
            cur.execute(
                "UPDATE rw_refresh_tokens SET rw_revoked_at = now() "
                "WHERE rw_user_id = %s AND rw_revoked_at IS NULL",
                (user_id,),
            )
