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
