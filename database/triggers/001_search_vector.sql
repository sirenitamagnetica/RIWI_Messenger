-- Mantiene rw_search_vector consistente con rw_content en cada insert/update,
-- e invalida el embedding pgvector cuando el contenido cambia (se regenera desde
-- el backend con el proveedor de embeddings configurado).
CREATE OR REPLACE FUNCTION rw_fn_messages_search_vector_update()
RETURNS trigger AS $$
BEGIN
    NEW.rw_search_vector := to_tsvector('spanish', NEW.rw_content);

    IF TG_OP = 'UPDATE' AND OLD.rw_content IS DISTINCT FROM NEW.rw_content THEN
        NEW.rw_embedding := NULL;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_rw_messages_search_vector ON rw_messages;
CREATE TRIGGER trg_rw_messages_search_vector
BEFORE INSERT OR UPDATE OF rw_content ON rw_messages
FOR EACH ROW
EXECUTE FUNCTION rw_fn_messages_search_vector_update();
