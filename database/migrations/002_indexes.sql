-- El índice FTS (idx_rw_messages_fts) se crea en la migración 005, junto con la
-- columna rw_search_vector de la que depende (mantenida por trigger, ver
-- database/triggers/001_search_vector.sql).

-- Índice HNSW para búsqueda por similitud de vectores
CREATE INDEX IF NOT EXISTS idx_rw_messages_embedding 
ON rw_messages USING hnsw (rw_embedding vector_cosine_ops);

-- Índices de llaves foráneas y fechas para optimizar JOINs y Keyset Pagination
CREATE INDEX IF NOT EXISTS idx_rw_messages_channel_created 
ON rw_messages (rw_channel_id, rw_created_at DESC, rw_message_id DESC);

CREATE INDEX IF NOT EXISTS idx_rw_channel_members_user 
ON rw_channel_members (rw_user_id);
