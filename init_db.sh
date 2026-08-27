#!/usr/bin/env bash
set -e

echo "1. Preparando directorios..."
mkdir -p database/migrations database/views database/procedures database/queries database/seed database/policies docs

echo "2. Creando migración inicial de tablas (si no existe)..."
cat << 'SCHEMA_EOF' > database/migrations/001_initial_schema.sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";

CREATE TABLE IF NOT EXISTS rw_users (
    rw_user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rw_email VARCHAR(255) UNIQUE NOT NULL,
    rw_password_hash VARCHAR(255) NOT NULL,
    rw_full_name VARCHAR(255) NOT NULL,
    rw_role VARCHAR(50) DEFAULT 'MEMBER',
    rw_created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rw_channels (
    rw_channel_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rw_name VARCHAR(100) UNIQUE NOT NULL,
    rw_is_private BOOLEAN DEFAULT FALSE,
    rw_created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rw_channel_members (
    rw_channel_id UUID REFERENCES rw_channels(rw_channel_id) ON DELETE CASCADE,
    rw_user_id UUID REFERENCES rw_users(rw_user_id) ON DELETE CASCADE,
    rw_joined_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (rw_channel_id, rw_user_id)
);

CREATE TABLE IF NOT EXISTS rw_messages (
    rw_message_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rw_channel_id UUID REFERENCES rw_channels(rw_channel_id) ON DELETE CASCADE,
    rw_user_id UUID REFERENCES rw_users(rw_user_id) ON DELETE CASCADE,
    rw_content TEXT NOT NULL,
    rw_embedding VECTOR(1536),
    rw_created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    rw_deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS rw_ai_usage (
    rw_usage_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rw_user_id UUID REFERENCES rw_users(rw_user_id) ON DELETE CASCADE,
    rw_prompt_tokens INT DEFAULT 0,
    rw_completion_tokens INT DEFAULT 0,
    rw_created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
SCHEMA_EOF

echo "3. Aplicando migraciones de tablas en PostgreSQL..."
docker compose exec -T db psql -U rw_admin -d andrea_lizcano_nakamoto -f /dev/stdin < database/migrations/001_initial_schema.sql

echo "4. Aplicando Vistas..."
docker compose exec -T db psql -U rw_admin -d andrea_lizcano_nakamoto -f /dev/stdin < database/views/001_user_conversations.sql

echo "5. Aplicando Procedimientos..."
docker compose exec -T db psql -U rw_admin -d andrea_lizcano_nakamoto -f /dev/stdin < database/procedures/001_user_management.sql

echo "6. Cargando Datos Semilla (Seed)..."
docker compose exec -T db psql -U rw_admin -d andrea_lizcano_nakamoto -f /dev/stdin < database/seed/seed.sql

echo "7. Verificando tablas creadas..."
docker compose exec -T db psql -U rw_admin -d andrea_lizcano_nakamoto -c "\dt"

echo "¡Inicialización de base de datos completada con éxito!"
