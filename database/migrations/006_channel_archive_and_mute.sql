-- Archivar (ocultar) en vez de borrar: los canales nunca se eliminan de
-- verdad, solo se archivan. Silenciar es una preferencia por membresía.
ALTER TABLE rw_channels
    ADD COLUMN IF NOT EXISTS rw_archived_at TIMESTAMPTZ;

ALTER TABLE rw_channel_members
    ADD COLUMN IF NOT EXISTS rw_muted BOOLEAN NOT NULL DEFAULT FALSE;
