-- Funciones transaccionales de mensajería. Cada una valida permisos dentro de la
-- propia base de datos usando app.current_user_id (fijado por el backend con
-- SET LOCAL al inicio de la transacción) y corre con SECURITY INVOKER para que
-- las políticas RLS y los GRANT del rol rw_app_user sigan aplicando sin bypass.
-- Si algo falla, la excepción aborta toda la transacción: no quedan rastros
-- parciales (ni el INSERT/UPDATE a medias, ni efectos secundarios).

CREATE OR REPLACE FUNCTION rw_fn_send_message(
    p_channel_id UUID,
    p_content TEXT
) RETURNS rw_messages
LANGUAGE plpgsql
SECURITY INVOKER
AS $$
DECLARE
    v_actor UUID := NULLIF(current_setting('app.current_user_id', true), '')::uuid;
    v_message rw_messages;
BEGIN
    IF v_actor IS NULL THEN
        RAISE EXCEPTION 'No hay actor autenticado' USING ERRCODE = '28000';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM rw_channel_members
        WHERE rw_channel_id = p_channel_id AND rw_user_id = v_actor
    ) THEN
        RAISE EXCEPTION 'El usuario % no es miembro del canal %', v_actor, p_channel_id
            USING ERRCODE = '42501';
    END IF;

    INSERT INTO rw_messages (rw_channel_id, rw_user_id, rw_content)
    VALUES (p_channel_id, v_actor, p_content)
    RETURNING * INTO v_message;

    RETURN v_message;
END;
$$;

CREATE OR REPLACE FUNCTION rw_fn_edit_message(
    p_message_id UUID,
    p_new_content TEXT
) RETURNS rw_messages
LANGUAGE plpgsql
SECURITY INVOKER
AS $$
DECLARE
    v_actor UUID := NULLIF(current_setting('app.current_user_id', true), '')::uuid;
    v_message rw_messages;
BEGIN
    IF v_actor IS NULL THEN
        RAISE EXCEPTION 'No hay actor autenticado' USING ERRCODE = '28000';
    END IF;

    -- El SELECT ya pasa por RLS: si el actor no es miembro del canal, esta
    -- consulta no ve la fila y cae en el "no encontrado" de abajo, sin filtrar
    -- si el mensaje existe o no a quien no tiene acceso.
    SELECT * INTO v_message FROM rw_messages WHERE rw_message_id = p_message_id;

    IF v_message.rw_message_id IS NULL THEN
        RAISE EXCEPTION 'Mensaje % no encontrado o sin acceso', p_message_id USING ERRCODE = 'P0002';
    END IF;

    IF v_message.rw_deleted_at IS NOT NULL THEN
        RAISE EXCEPTION 'No se puede editar un mensaje eliminado' USING ERRCODE = '55000';
    END IF;

    IF v_message.rw_user_id <> v_actor THEN
        RAISE EXCEPTION 'El usuario % no es autor del mensaje %', v_actor, p_message_id
            USING ERRCODE = '42501';
    END IF;

    UPDATE rw_messages
    SET rw_content = p_new_content
    WHERE rw_message_id = p_message_id
    RETURNING * INTO v_message;

    RETURN v_message;
END;
$$;

CREATE OR REPLACE FUNCTION rw_fn_delete_message(
    p_message_id UUID
) RETURNS rw_messages
LANGUAGE plpgsql
SECURITY INVOKER
AS $$
DECLARE
    v_actor UUID := NULLIF(current_setting('app.current_user_id', true), '')::uuid;
    v_message rw_messages;
BEGIN
    IF v_actor IS NULL THEN
        RAISE EXCEPTION 'No hay actor autenticado' USING ERRCODE = '28000';
    END IF;

    SELECT * INTO v_message FROM rw_messages WHERE rw_message_id = p_message_id;

    IF v_message.rw_message_id IS NULL THEN
        RAISE EXCEPTION 'Mensaje % no encontrado o sin acceso', p_message_id USING ERRCODE = 'P0002';
    END IF;

    IF v_message.rw_user_id <> v_actor THEN
        RAISE EXCEPTION 'El usuario % no es autor del mensaje %', v_actor, p_message_id
            USING ERRCODE = '42501';
    END IF;

    IF v_message.rw_deleted_at IS NOT NULL THEN
        RETURN v_message; -- idempotente: ya estaba eliminado
    END IF;

    -- Soft delete únicamente: prohibido el borrado físico de mensajes.
    UPDATE rw_messages
    SET rw_deleted_at = now()
    WHERE rw_message_id = p_message_id
    RETURNING * INTO v_message;

    RETURN v_message;
END;
$$;
