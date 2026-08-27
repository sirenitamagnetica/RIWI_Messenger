-- Columna materializada para búsqueda full-text, mantenida por un trigger
-- (database/triggers/001_search_vector.sql) en vez de un índice de expresión,
-- para cumplir explícitamente el requisito de "trigger que mantenga el vector
-- de búsqueda consistente".
ALTER TABLE rw_messages
    ADD COLUMN IF NOT EXISTS rw_search_vector tsvector;

-- Backfill de filas existentes (el trigger solo cubre inserts/updates futuros).
UPDATE rw_messages
SET rw_search_vector = to_tsvector('spanish', rw_content)
WHERE rw_search_vector IS NULL;

-- DROP explícito: en el arranque inicial del contenedor ya pudo crearse este
-- índice apuntando a la expresión vieja (to_tsvector sobre rw_content); un
-- CREATE INDEX IF NOT EXISTS con el mismo nombre no lo reemplazaría.
DROP INDEX IF EXISTS idx_rw_messages_fts;
CREATE INDEX idx_rw_messages_fts
ON rw_messages USING gin(rw_search_vector);
