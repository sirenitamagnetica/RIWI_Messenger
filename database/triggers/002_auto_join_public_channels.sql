-- Cualquier usuario nuevo queda automáticamente en los canales públicos
-- (ej. "general"), para que su mensaje de bienvenida sea lo primero que ve
-- al iniciar sesión, sin necesitar un flujo de registro.
CREATE OR REPLACE FUNCTION rw_fn_auto_join_public_channels()
RETURNS trigger AS $$
BEGIN
    INSERT INTO rw_channel_members (rw_channel_id, rw_user_id)
    SELECT rw_channel_id, NEW.rw_user_id
    FROM rw_channels
    WHERE rw_is_private = FALSE AND rw_archived_at IS NULL
    ON CONFLICT DO NOTHING;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_auto_join_public_channels ON rw_users;
CREATE TRIGGER trg_auto_join_public_channels
AFTER INSERT ON rw_users
FOR EACH ROW
EXECUTE FUNCTION rw_fn_auto_join_public_channels();
