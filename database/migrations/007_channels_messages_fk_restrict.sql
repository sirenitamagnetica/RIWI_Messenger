-- Igual que con rw_messages.rw_user_id (migración 004): un canal con mensajes
-- no se puede borrar en cascada, porque eso borraría esos mensajes físicamente
-- (prohibido). RESTRICT obliga a archivar en vez de borrar cuando hay
-- contenido; solo un canal vacío puede eliminarse de verdad.
ALTER TABLE rw_messages
    DROP CONSTRAINT rw_messages_rw_channel_id_fkey,
    ADD CONSTRAINT rw_messages_rw_channel_id_fkey
        FOREIGN KEY (rw_channel_id) REFERENCES rw_channels(rw_channel_id) ON DELETE RESTRICT;
