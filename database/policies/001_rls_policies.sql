-- Requiere la variable psql "app_db_password" (ej. -v app_db_password="$APP_DB_PASSWORD",
-- ya la pasa init_db.sh): evita hardcodear la contraseña real del rol de
-- aplicación en un archivo versionado en git.

-- Habilitar Row Level Security
ALTER TABLE rw_channels ENABLE ROW LEVEL SECURITY;
ALTER TABLE rw_messages ENABLE ROW LEVEL SECURITY;

-- Crear Rol de Aplicación sin BYPASSRLS. La contraseña se fija después, en una
-- sentencia normal (no dentro de este bloque $$): psql no sustituye
-- variables :'var' dentro de dollar-quoting, así que hacerlo aquí dejaría la
-- contraseña literal sin reemplazar.
DO $$
BEGIN
   IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'rw_app_user') THEN
      CREATE ROLE rw_app_user WITH NOSUPERUSER NOBYPASSRLS;
   END IF;
END
$$;

ALTER ROLE rw_app_user WITH LOGIN PASSWORD :'app_db_password';

GRANT USAGE ON SCHEMA public TO rw_app_user;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO rw_app_user;
-- DELETE explícito en todo MENOS rw_messages: el borrado físico de mensajes está
-- prohibido (solo soft delete vía rw_deleted_at); el resto de entidades sí puede
-- eliminarse (ej. rw_sp_manage_user borrando una cuenta).
GRANT DELETE ON rw_users, rw_channels, rw_channel_members, rw_ai_usage,
    rw_message_reads, rw_refresh_tokens TO rw_app_user;

-- Política RLS Canales: Visibles si son públicos o si el actor es miembro
DROP POLICY IF EXISTS rw_channels_membership_policy ON rw_channels;
CREATE POLICY rw_channels_membership_policy ON rw_channels
    FOR SELECT
    USING (
        rw_is_private = FALSE 
        OR 
        EXISTS (
            SELECT 1 FROM rw_channel_members m
            WHERE m.rw_channel_id = rw_channels.rw_channel_id
              AND m.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid
        )
    );

-- Política RLS Canales: Crear un canal requiere un actor autenticado. La
-- membresía del creador se agrega aparte (INSERT en rw_channel_members), no
-- puede exigirse aquí porque la fila del canal todavía no existe al momento
-- del chequeo.
DROP POLICY IF EXISTS rw_channels_insert_policy ON rw_channels;
CREATE POLICY rw_channels_insert_policy ON rw_channels
    FOR INSERT
    WITH CHECK (
        NULLIF(current_setting('app.current_user_id', true), '') IS NOT NULL
    );

-- Política RLS Canales: Actualizar (ej. archivar) requiere ser miembro.
DROP POLICY IF EXISTS rw_channels_update_policy ON rw_channels;
CREATE POLICY rw_channels_update_policy ON rw_channels
    FOR UPDATE
    USING (
        EXISTS (
            SELECT 1 FROM rw_channel_members m
            WHERE m.rw_channel_id = rw_channels.rw_channel_id
              AND m.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid
        )
    );

-- Política RLS Canales: Borrar requiere ser miembro del canal. La validación
-- de que además debe ser ADMIN vive en rw_fn_delete_channel (defensa en
-- profundidad: RLS acota a "miembro", la función acota a "admin miembro").
DROP POLICY IF EXISTS rw_channels_delete_policy ON rw_channels;
CREATE POLICY rw_channels_delete_policy ON rw_channels
    FOR DELETE
    USING (
        EXISTS (
            SELECT 1 FROM rw_channel_members m
            WHERE m.rw_channel_id = rw_channels.rw_channel_id
              AND m.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid
        )
    );

-- Política RLS Mensajes: Accesibles únicamente si el actor es miembro del canal
DROP POLICY IF EXISTS rw_messages_membership_policy ON rw_messages;
CREATE POLICY rw_messages_membership_policy ON rw_messages
    FOR ALL
    USING (
        EXISTS (
            SELECT 1 FROM rw_channel_members m
            WHERE m.rw_channel_id = rw_messages.rw_channel_id
              AND m.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid
        )
    );
