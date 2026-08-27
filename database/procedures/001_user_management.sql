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

CREATE OR REPLACE PROCEDURE rw_sp_manage_user(
    IN p_user_id UUID,
    IN p_full_name VARCHAR,
    IN p_action VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF p_action = 'UPDATE' THEN
        UPDATE rw_users 
        SET rw_full_name = COALESCE(p_full_name, rw_full_name)
        WHERE rw_user_id = p_user_id;
    ELSIF p_action = 'DELETE' THEN
        DELETE FROM rw_users WHERE rw_user_id = p_user_id;
    ELSE
        RAISE EXCEPTION 'Acción no válida: %', p_action;
    END IF;
END;
$$;
