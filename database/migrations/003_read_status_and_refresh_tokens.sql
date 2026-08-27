-- Requisito: al menos un CHECK. Restringe rol a los dos valores de negocio válidos.
-- (ALTER TABLE ADD CONSTRAINT no soporta IF NOT EXISTS; se envuelve en un DO
-- block para poder reaplicar este archivo sin error si ya se corrió antes.)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_rw_users_role') THEN
        ALTER TABLE rw_users ADD CONSTRAINT chk_rw_users_role CHECK (rw_role IN ('ADMIN', 'MEMBER'));
    END IF;
END $$;

-- Requisito: al menos un CHECK adicional. Evita mensajes vacíos o solo espacios.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_rw_messages_content_not_blank') THEN
        ALTER TABLE rw_messages ADD CONSTRAINT chk_rw_messages_content_not_blank CHECK (btrim(rw_content) <> '');
    END IF;
END $$;

-- Estados de lectura por canal/usuario (mencionado en la descripción del proyecto,
-- ausente del esquema inicial).
CREATE TABLE IF NOT EXISTS rw_message_reads (
    rw_channel_id UUID NOT NULL REFERENCES rw_channels(rw_channel_id) ON DELETE CASCADE,
    rw_user_id UUID NOT NULL REFERENCES rw_users(rw_user_id) ON DELETE CASCADE,
    -- ON DELETE SET NULL: si el mensaje leído deja de existir no debe arrastrar el
    -- borrado del registro de lectura, solo perder la referencia puntual.
    rw_last_read_message_id UUID REFERENCES rw_messages(rw_message_id) ON DELETE SET NULL,
    rw_last_read_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (rw_channel_id, rw_user_id)
);

-- Refresh tokens con rotación, requeridos por el flujo de autenticación.
CREATE TABLE IF NOT EXISTS rw_refresh_tokens (
    rw_token_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    -- ON DELETE CASCADE: los tokens de un usuario eliminado no tienen razón de ser.
    rw_user_id UUID NOT NULL REFERENCES rw_users(rw_user_id) ON DELETE CASCADE,
    rw_token_hash VARCHAR(255) NOT NULL UNIQUE,
    rw_created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    rw_expires_at TIMESTAMPTZ NOT NULL,
    rw_revoked_at TIMESTAMPTZ,
    -- ON DELETE SET NULL: conserva la cadena de rotación como historial aunque el
    -- token sucesor se elimine.
    rw_replaced_by_token_id UUID REFERENCES rw_refresh_tokens(rw_token_id) ON DELETE SET NULL
);

-- Requisito: al menos un índice único parcial. Garantiza un único refresh token
-- activo (no revocado) por usuario en todo momento.
CREATE UNIQUE INDEX IF NOT EXISTS idx_rw_refresh_tokens_active_per_user
    ON rw_refresh_tokens (rw_user_id)
    WHERE rw_revoked_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_rw_refresh_tokens_user
    ON rw_refresh_tokens (rw_user_id);

CREATE INDEX IF NOT EXISTS idx_rw_message_reads_user
    ON rw_message_reads (rw_user_id);
