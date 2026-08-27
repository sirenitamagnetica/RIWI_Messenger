CREATE OR REPLACE VIEW rw_vw_user_conversations AS
SELECT
    c.rw_channel_id,
    c.rw_name AS rw_channel_name,
    c.rw_is_private,
    m.rw_message_id AS rw_last_message_id,
    m.rw_content AS rw_last_message_content,
    m.rw_created_at AS rw_last_message_at,
    u.rw_full_name AS rw_last_message_sender,
    r.rw_last_read_at,
    (
        SELECT count(*)
        FROM rw_messages um
        WHERE um.rw_channel_id = c.rw_channel_id
          AND um.rw_deleted_at IS NULL
          AND um.rw_created_at > COALESCE(r.rw_last_read_at, '-infinity'::timestamptz)
    ) AS rw_unread_count,
    c.rw_archived_at,
    cm.rw_muted
FROM rw_channels c
JOIN rw_channel_members cm ON c.rw_channel_id = cm.rw_channel_id
LEFT JOIN LATERAL (
    SELECT rw_message_id, rw_content, rw_created_at, rw_user_id
    FROM rw_messages
    WHERE rw_channel_id = c.rw_channel_id AND rw_deleted_at IS NULL
    ORDER BY rw_created_at DESC, rw_message_id DESC
    LIMIT 1
) m ON TRUE
LEFT JOIN rw_users u ON m.rw_user_id = u.rw_user_id
LEFT JOIN rw_message_reads r ON r.rw_channel_id = c.rw_channel_id
    AND r.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid
WHERE cm.rw_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid;
