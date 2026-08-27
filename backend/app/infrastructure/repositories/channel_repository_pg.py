import uuid
from datetime import datetime, timezone
from typing import Any

import psycopg

from app.domain.entities.channel import Channel
from app.domain.interfaces.channel_repository import ChannelRepository
from app.infrastructure.database.connection import db_transaction
from app.infrastructure.database.errors import translate_pg_error


class PgChannelRepository(ChannelRepository):
    def create(self, actor_id: str, name: str, is_private: bool) -> Channel:
        # OJO: no se puede usar INSERT ... RETURNING aquí. Postgres evalúa la
        # política RLS de SELECT sobre la fila que RETURNING "lee de vuelta",
        # y esa política exige membresía; el creador todavía no es miembro en
        # ese punto. Por eso generamos el ID en la app, insertamos canal y
        # membresía primero, y recién después hacemos un SELECT aparte (ya con
        # el actor como miembro, la política de SELECT lo deja pasar).
        channel_id = str(uuid.uuid4())
        with db_transaction(actor_id) as cur:
            try:
                cur.execute(
                    "INSERT INTO rw_channels (rw_channel_id, rw_name, rw_is_private) VALUES (%s, %s, %s)",
                    (channel_id, name, is_private),
                )
                cur.execute(
                    "INSERT INTO rw_channel_members (rw_channel_id, rw_user_id) VALUES (%s, %s)",
                    (channel_id, actor_id),
                )
                cur.execute(
                    "SELECT rw_channel_id, rw_name, rw_is_private, rw_created_at "
                    "FROM rw_channels WHERE rw_channel_id = %s",
                    (channel_id,),
                )
                channel_row = cur.fetchone()
            except psycopg.Error as e:
                raise translate_pg_error(e) from e
        return Channel(
            id=str(channel_row["rw_channel_id"]),
            name=channel_row["rw_name"],
            is_private=channel_row["rw_is_private"],
            created_at=channel_row["rw_created_at"],
        )

    def add_member(self, actor_id: str, channel_id: str, user_id: str) -> None:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute(
                    "INSERT INTO rw_channel_members (rw_channel_id, rw_user_id) "
                    "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                    (channel_id, user_id),
                )
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def get_user_conversations(self, actor_id: str) -> list[dict[str, Any]]:
        with db_transaction(actor_id) as cur:
            cur.execute("SELECT * FROM rw_vw_user_conversations")
            rows = cur.fetchall()
        return rows

    def archive(self, actor_id: str, channel_id: str, archived: bool) -> None:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute(
                    "UPDATE rw_channels SET rw_archived_at = %s WHERE rw_channel_id = %s",
                    (datetime.now(timezone.utc) if archived else None, channel_id),
                )
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def set_muted(self, actor_id: str, channel_id: str, muted: bool) -> None:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute(
                    "UPDATE rw_channel_members SET rw_muted = %s "
                    "WHERE rw_channel_id = %s AND rw_user_id = %s",
                    (muted, channel_id, actor_id),
                )
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def delete(self, actor_id: str, channel_id: str) -> None:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute("SELECT rw_fn_delete_channel(%s)", (channel_id,))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e

    def is_member(self, actor_id: str, channel_id: str) -> bool:
        with db_transaction(actor_id) as cur:
            cur.execute(
                "SELECT 1 FROM rw_channel_members WHERE rw_channel_id = %s AND rw_user_id = %s",
                (channel_id, actor_id),
            )
            row = cur.fetchone()
        return row is not None

    def mark_channel_read(self, actor_id: str, channel_id: str) -> None:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute(
                    """
                    INSERT INTO rw_message_reads
                        (rw_channel_id, rw_user_id, rw_last_read_message_id, rw_last_read_at)
                    SELECT %s, %s, rw_message_id, rw_created_at
                    FROM rw_messages
                    WHERE rw_channel_id = %s AND rw_deleted_at IS NULL
                    ORDER BY rw_created_at DESC, rw_message_id DESC
                    LIMIT 1
                    ON CONFLICT (rw_channel_id, rw_user_id) DO UPDATE SET
                        rw_last_read_message_id = EXCLUDED.rw_last_read_message_id,
                        rw_last_read_at = EXCLUDED.rw_last_read_at
                    """,
                    (channel_id, actor_id, channel_id),
                )
            except psycopg.Error as e:
                raise translate_pg_error(e) from e
