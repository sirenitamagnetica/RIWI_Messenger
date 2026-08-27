-- Password de demo para ambos usuarios: "Riwi123!" (documentado en README.md).
INSERT INTO rw_users (rw_user_id, rw_email, rw_password_hash, rw_full_name, rw_role) VALUES
('a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'andrea@riwi.io', '$argon2id$v=19$m=65536,t=3,p=4$qglKvAOISknbZahwZ9VKVg$kVla0CbfMqlD9ETYvhkhZEw95PRLgHWO8JzMpDo1OOE', 'Andrea Lizcano', 'ADMIN'),
('b0eebc99-9c0b-4ef8-bb6d-6bb9bd380a22', 'juan@riwi.io', '$argon2id$v=19$m=65536,t=3,p=4$vHj0T7dsLLaBaTFYt3dNww$Ln6x8R5q2tk9p18FjvxHHGm0v67Fvu3AzOueff2GZ5g', 'Juan Perez', 'MEMBER')
ON CONFLICT (rw_user_id) DO NOTHING;

INSERT INTO rw_channels (rw_channel_id, rw_name, rw_is_private) VALUES
('d0eebc99-9c0b-4ef8-bb6d-6bb9bd380a44', 'general', FALSE),
('e0eebc99-9c0b-4ef8-bb6d-6bb9bd380a55', 'proyecto-ai', TRUE)
ON CONFLICT (rw_channel_id) DO NOTHING;

INSERT INTO rw_channel_members (rw_channel_id, rw_user_id) VALUES
('d0eebc99-9c0b-4ef8-bb6d-6bb9bd380a44', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11'),
('d0eebc99-9c0b-4ef8-bb6d-6bb9bd380a44', 'b0eebc99-9c0b-4ef8-bb6d-6bb9bd380a22'),
('e0eebc99-9c0b-4ef8-bb6d-6bb9bd380a55', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11')
ON CONFLICT (rw_channel_id, rw_user_id) DO NOTHING;

INSERT INTO rw_messages (rw_message_id, rw_channel_id, rw_user_id, rw_content) VALUES
('f0eebc99-9c0b-4ef8-bb6d-6bb9bd380a66', 'd0eebc99-9c0b-4ef8-bb6d-6bb9bd380a44', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Bienvenidos al canal general de RIWI internal messenger.'),
('f1eebc99-9c0b-4ef8-bb6d-6bb9bd380a77', 'e0eebc99-9c0b-4ef8-bb6d-6bb9bd380a55', 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Documentación confidencial sobre la arquitectura del copiloto RAG con RLS activo.')
ON CONFLICT (rw_message_id) DO NOTHING;
