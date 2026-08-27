-- Eliminar un canal es una operación destructiva reservada a ADMIN, validada
-- en la base de datos (no solo en el backend). Si el canal tiene mensajes, la
-- FK RESTRICT (migración 007) bloquea el borrado: solo un canal vacío se
-- puede eliminar de verdad; el resto debe archivarse.
CREATE OR REPLACE FUNCTION rw_fn_delete_channel(p_channel_id UUID)
RETURNS void
LANGUAGE plpgsql
SECURITY INVOKER
AS $$
DECLARE
    v_actor UUID := NULLIF(current_setting('app.current_user_id', true), '')::uuid;
    v_actor_role VARCHAR;
BEGIN
    IF v_actor IS NULL THEN
        RAISE EXCEPTION 'No hay actor autenticado' USING ERRCODE = '28000';
    END IF;

    SELECT rw_role INTO v_actor_role FROM rw_users WHERE rw_user_id = v_actor;

    IF v_actor_role IS DISTINCT FROM 'ADMIN' THEN
        RAISE EXCEPTION 'Solo un administrador puede eliminar un canal' USING ERRCODE = '42501';
    END IF;

    DELETE FROM rw_channels WHERE rw_channel_id = p_channel_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Canal % no encontrado', p_channel_id USING ERRCODE = 'P0002';
    END IF;
END;
$$;
