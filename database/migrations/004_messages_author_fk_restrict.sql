-- Los mensajes están protegidos contra borrado físico (rw_deleted_at, soft delete
-- únicamente). La FK original (ON DELETE CASCADE) permitía que borrar un usuario
-- borrara físicamente en cascada todos sus mensajes, violando esa regla por la
-- puerta de atrás. RESTRICT bloquea el borrado del usuario mientras existan
-- mensajes suyos; rw_sp_manage_user debe reasignar/anonimizar antes de eliminar.
ALTER TABLE rw_messages
    DROP CONSTRAINT rw_messages_rw_user_id_fkey,
    ADD CONSTRAINT rw_messages_rw_user_id_fkey
        FOREIGN KEY (rw_user_id) REFERENCES rw_users(rw_user_id) ON DELETE RESTRICT;
