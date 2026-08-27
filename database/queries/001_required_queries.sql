-- Consulta 1: Historial con Keyset Pagination
SELECT rw_message_id, rw_channel_id, rw_user_id, rw_content, rw_created_at
FROM rw_messages
WHERE rw_channel_id = :channel_id
  AND rw_deleted_at IS NULL
  AND (:cursor_created_at IS NULL OR (rw_created_at, rw_message_id) < (:cursor_created_at, :cursor_message_id))
ORDER BY rw_created_at DESC, rw_message_id DESC
LIMIT :limit_val;

-- Consulta 2: Búsqueda con Highlight
SELECT 
    m.rw_message_id,
    m.rw_channel_id,
    m.rw_content,
    ts_headline('spanish', m.rw_content, plainto_tsquery('spanish', :search_term), 
                'StartSel=<mark>, StopSel=</mark>') AS rw_highlighted_content,
    m.rw_created_at
FROM rw_messages m
WHERE m.rw_deleted_at IS NULL
  AND to_tsvector('spanish', m.rw_content) @@ plainto_tsquery('spanish', :search_term)
ORDER BY m.rw_created_at DESC;

-- Consulta 3: Recuperación Contexto RAG con pgvector
SELECT 
    m.rw_message_id,
    m.rw_channel_id,
    c.rw_name AS rw_channel_name,
    m.rw_content,
    1 - (m.rw_embedding <=> :query_embedding::vector) AS rw_similarity
FROM rw_messages m
JOIN rw_channels c ON m.rw_channel_id = c.rw_channel_id
WHERE m.rw_deleted_at IS NULL
  AND m.rw_embedding IS NOT NULL
ORDER BY m.rw_embedding <=> :query_embedding::vector ASC
LIMIT :top_k;

-- Consulta 4: Consumo acumulado IA por usuario
SELECT 
    u.rw_user_id,
    u.rw_full_name,
    COALESCE(SUM(a.rw_prompt_tokens), 0) AS rw_total_prompt_tokens,
    COALESCE(SUM(a.rw_completion_tokens), 0) AS rw_total_completion_tokens,
    COALESCE(SUM(a.rw_prompt_tokens + a.rw_completion_tokens), 0) AS rw_total_tokens,
    COUNT(a.rw_usage_id) AS rw_total_queries
FROM rw_users u
LEFT JOIN rw_ai_usage a ON u.rw_user_id = a.rw_user_id
GROUP BY u.rw_user_id, u.rw_full_name;
