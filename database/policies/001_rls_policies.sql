-- Habilitar Row Level Security
ALTER TABLE rw_channels ENABLE ROW LEVEL SECURITY;
ALTER TABLE rw_messages ENABLE ROW LEVEL SECURITY;

-- Crear Rol de Aplicación sin BYPASSRLS
DO $$
BEGIN
   IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'rw_app_user') THEN
      CREATE ROLE rw_app_user WITH LOGIN PASSWORD 'Rw_4812_App_Rol3P@ss!' NOSUPERUSER NOBYPASSRLS;
   ELSE
      ALTER ROLE rw_app_user WITH PASSWORD 'Rw_4812_App_Rol3P@ss!';
   END IF;
END
$$;

GRANT USAGE ON SCHEMA public TO rw_app_user;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO rw_app_user;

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
