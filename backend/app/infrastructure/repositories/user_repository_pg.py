from typing import Optional

import psycopg

from app.domain.entities.user import User
from app.domain.interfaces.user_repository import UserRepository
from app.infrastructure.database.connection import db_transaction
from app.infrastructure.database.errors import translate_pg_error


def _row_to_user(row: dict) -> User:
    return User(
        id=str(row["rw_user_id"]),
        email=row["rw_email"],
        full_name=row["rw_full_name"],
        role=row["rw_role"],
        password_hash=row["rw_password_hash"],
    )


class PgUserRepository(UserRepository):
    def get_by_email(self, email: str) -> Optional[User]:
        with db_transaction(actor_id=None) as cur:
            cur.execute(
                "SELECT rw_user_id, rw_email, rw_full_name, rw_role, rw_password_hash "
                "FROM rw_users WHERE rw_email = %s",
                (email,),
            )
            row = cur.fetchone()
        return _row_to_user(row) if row else None

    def get_profile(self, actor_id: str, user_id: str) -> Optional[User]:
        with db_transaction(actor_id=actor_id) as cur:
            cur.execute("CALL rw_sp_get_user_profile(%s)", (user_id,))
            row = cur.fetchone()
        if row is None or row.get("p_email") is None:
            return None
        return User(
            id=user_id,
            email=row["p_email"],
            full_name=row["p_full_name"],
            role=row["p_role"],
            password_hash="",
        )

    def update_profile(self, actor_id: str, user_id: str, full_name: str) -> None:
        with db_transaction(actor_id=actor_id) as cur:
            try:
                cur.execute("CALL rw_sp_manage_user(%s, %s, %s)", (user_id, full_name, "UPDATE"))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def delete(self, actor_id: str, user_id: str) -> None:
        with db_transaction(actor_id=actor_id) as cur:
            try:
                cur.execute("CALL rw_sp_manage_user(%s, %s, %s)", (user_id, None, "DELETE"))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def list_all(self, actor_id: str) -> list[User]:
        with db_transaction(actor_id=actor_id) as cur:
            cur.execute(
                "SELECT rw_user_id, rw_email, rw_full_name, rw_role, rw_password_hash "
                "FROM rw_users ORDER BY rw_full_name"
            )
            rows = cur.fetchall()
        return [_row_to_user(row) for row in rows]
