from typing import Any

from app.domain.interfaces.ai_usage_repository import AIUsageRepository
from app.infrastructure.database.connection import db_transaction


class PgAIUsageRepository(AIUsageRepository):
    def log_usage(self, actor_id: str, prompt_tokens: int, completion_tokens: int) -> None:
        with db_transaction(actor_id) as cur:
            cur.execute(
                "INSERT INTO rw_ai_usage (rw_user_id, rw_prompt_tokens, rw_completion_tokens) "
                "VALUES (%s, %s, %s)",
                (actor_id, prompt_tokens, completion_tokens),
            )

    def get_usage_by_user(self, actor_id: str) -> list[dict[str, Any]]:
        query = """
            SELECT
                u.rw_user_id,
                u.rw_full_name,
                COALESCE(SUM(a.rw_prompt_tokens), 0) AS rw_total_prompt_tokens,
                COALESCE(SUM(a.rw_completion_tokens), 0) AS rw_total_completion_tokens,
                COALESCE(SUM(a.rw_prompt_tokens + a.rw_completion_tokens), 0) AS rw_total_tokens,
                COUNT(a.rw_usage_id) AS rw_total_queries
            FROM rw_users u
            LEFT JOIN rw_ai_usage a ON u.rw_user_id = a.rw_user_id
            WHERE u.rw_user_id = %s
            GROUP BY u.rw_user_id, u.rw_full_name
        """
        with db_transaction(actor_id) as cur:
            cur.execute(query, (actor_id,))
            rows = cur.fetchall()
        return rows
