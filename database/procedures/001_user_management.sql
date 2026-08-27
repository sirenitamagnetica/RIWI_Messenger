CREATE OR REPLACE PROCEDURE rw_sp_get_user_profile(
    IN p_user_id UUID,
    INOUT p_email VARCHAR DEFAULT NULL,
    INOUT p_full_name VARCHAR DEFAULT NULL,
    INOUT p_role VARCHAR DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
BEGIN
    SELECT rw_email, rw_full_name, rw_role
    INTO p_email, p_full_name, p_role
    FROM rw_users
    WHERE rw_user_id = p_user_id;
END;
$$;

-- Valida permisos en la propia base de datos: solo el dueño de la cuenta o un
-- ADMIN pueden editar/eliminar. El actor viene de app.current_user_id, fijado
-- por el backend a partir del JWT, nunca del cuerpo de la petición.
CREATE OR REPLACE PROCEDURE rw_sp_manage_user(
    IN p_user_id UUID,
    IN p_full_name VARCHAR,
    IN p_action VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_actor UUID := NULLIF(current_setting('app.current_user_id', true), '')::uuid;
    v_actor_role VARCHAR;
BEGIN
    IF v_actor IS NULL THEN
        RAISE EXCEPTION 'No hay actor autenticado' USING ERRCODE = '28000';
    END IF;

    SELECT rw_role INTO v_actor_role FROM rw_users WHERE rw_user_id = v_actor;

    IF v_actor_role IS NULL THEN
        RAISE EXCEPTION 'Actor % no existe', v_actor USING ERRCODE = '28000';
    END IF;

    IF v_actor <> p_user_id AND v_actor_role <> 'ADMIN' THEN
        RAISE EXCEPTION 'El usuario % no tiene permisos para modificar al usuario %', v_actor, p_user_id
            USING ERRCODE = '42501';
    END IF;

    IF p_action = 'UPDATE' THEN
        UPDATE rw_users
        SET rw_full_name = COALESCE(p_full_name, rw_full_name)
        WHERE rw_user_id = p_user_id;

        IF NOT FOUND THEN
            RAISE EXCEPTION 'Usuario % no encontrado', p_user_id USING ERRCODE = 'P0002';
        END IF;
    ELSIF p_action = 'DELETE' THEN
        -- Si el usuario tiene mensajes, la FK RESTRICT (migración 004) frena el
        -- borrado con un error de FK: no hay forma de que esto cascadee y borre
        -- mensajes físicamente.
        DELETE FROM rw_users WHERE rw_user_id = p_user_id;

        IF NOT FOUND THEN
            RAISE EXCEPTION 'Usuario % no encontrado', p_user_id USING ERRCODE = 'P0002';
        END IF;
    ELSE
        RAISE EXCEPTION 'Acción no válida: %', p_action USING ERRCODE = '22023';
    END IF;
END;
$$;
