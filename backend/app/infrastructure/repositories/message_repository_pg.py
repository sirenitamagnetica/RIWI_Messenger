from datetime import datetime
from typing import Any, Optional

import psycopg

from app.domain.entities.message import Message
from app.domain.interfaces.message_repository import MessageRepository
from app.infrastructure.database.connection import db_transaction
from app.infrastructure.database.errors import translate_pg_error


def _row_to_message(row: dict) -> Message:
    return Message(
        id=str(row["rw_message_id"]),
        channel_id=str(row["rw_channel_id"]),
        user_id=str(row["rw_user_id"]),
        content=row["rw_content"],
        created_at=row["rw_created_at"],
        deleted_at=row.get("rw_deleted_at"),
    )


def _embedding_to_vector_literal(embedding: list[float]) -> str:
    return "[" + ",".join(repr(float(x)) for x in embedding) + "]"


class PgMessageRepository(MessageRepository):
    def send(self, actor_id: str, channel_id: str, content: str) -> Message:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute("SELECT * FROM rw_fn_send_message(%s, %s)", (channel_id, content))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e
            row = cur.fetchone()
        return _row_to_message(row)

    def edit(self, actor_id: str, message_id: str, new_content: str) -> Message:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute("SELECT * FROM rw_fn_edit_message(%s, %s)", (message_id, new_content))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e
            row = cur.fetchone()
        return _row_to_message(row)

    def delete(self, actor_id: str, message_id: str) -> Message:
        with db_transaction(actor_id) as cur:
            try:
                cur.execute("SELECT * FROM rw_fn_delete_message(%s)", (message_id,))
            except psycopg.Error as e:
                raise translate_pg_error(e) from e
            row = cur.fetchone()
        return _row_to_message(row)

    def get_channel_history(
        self,
        actor_id: str,
        channel_id: str,
        cursor_created_at: Optional[datetime],
        cursor_message_id: Optional[str],
        limit: int,
    ) -> list[Message]:
        query = """
            SELECT rw_message_id, rw_channel_id, rw_user_id, rw_content, rw_created_at, rw_deleted_at
            FROM rw_messages
            WHERE rw_channel_id = %s
              AND rw_deleted_at IS NULL
              AND (
                    %s::timestamptz IS NULL
                    OR (rw_created_at, rw_message_id) < (%s::timestamptz, %s::uuid)
                  )
            ORDER BY rw_created_at DESC, rw_message_id DESC
            LIMIT %s
        """
        with db_transaction(actor_id) as cur:
            cur.execute(
                query,
                (channel_id, cursor_created_at, cursor_created_at, cursor_message_id, limit),
            )
            rows = cur.fetchall()
        return [_row_to_message(r) for r in rows]

    def search(self, actor_id: str, search_term: str) -> list[dict[str, Any]]:
        query = """
            SELECT
                m.rw_message_id,
                m.rw_channel_id,
                m.rw_content,
                ts_headline('spanish', m.rw_content, plainto_tsquery('spanish', %s),
                            'StartSel=<mark>, StopSel=</mark>') AS rw_highlighted_content,
                m.rw_created_at
            FROM rw_messages m
            WHERE m.rw_deleted_at IS NULL
              AND m.rw_search_vector @@ plainto_tsquery('spanish', %s)
            ORDER BY m.rw_created_at DESC
        """
        with db_transaction(actor_id) as cur:
            cur.execute(query, (search_term, search_term))
            rows = cur.fetchall()
        return rows

    def set_embedding(self, actor_id: str, message_id: str, embedding: list[float]) -> None:
        embedding_literal = _embedding_to_vector_literal(embedding)
        with db_transaction(actor_id) as cur:
            cur.execute(
                "UPDATE rw_messages SET rw_embedding = %s::vector WHERE rw_message_id = %s",
                (embedding_literal, message_id),
            )

    def retrieve_context_for_copilot(
        self, actor_id: str, query_embedding: list[float], top_k: int
    ) -> list[dict[str, Any]]:
        embedding_literal = _embedding_to_vector_literal(query_embedding)
        query = """
            SELECT
                m.rw_message_id,
                m.rw_channel_id,
                c.rw_name AS rw_channel_name,
                m.rw_content,
                m.rw_created_at,
                1 - (m.rw_embedding <=> %s::vector) AS rw_similarity
            FROM rw_messages m
            JOIN rw_channels c ON m.rw_channel_id = c.rw_channel_id
            WHERE m.rw_deleted_at IS NULL
              AND m.rw_embedding IS NOT NULL
            ORDER BY m.rw_embedding <=> %s::vector ASC
            LIMIT %s
        """
        # La restricción de permisos NO vive aquí: RLS (app.current_user_id,
        # fijado por db_transaction) ya filtra rw_messages a los canales donde
        # el actor es miembro antes de que estas filas lleguen al copiloto.
        with db_transaction(actor_id) as cur:
            cur.execute(query, (embedding_literal, embedding_literal, top_k))
            rows = cur.fetchall()
        return rows
