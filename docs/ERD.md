# Modelo Entidad-Relación — RIWI Internal Messenger

## Diagrama

```mermaid
erDiagram
    RW_USERS ||--o{ RW_CHANNEL_MEMBERS : "pertenece a"
    RW_CHANNELS ||--o{ RW_CHANNEL_MEMBERS : "tiene"
    RW_USERS ||--o{ RW_MESSAGES : "autor de"
    RW_CHANNELS ||--o{ RW_MESSAGES : "contiene"
    RW_USERS ||--o{ RW_AI_USAGE : "consume"
    RW_USERS ||--o{ RW_REFRESH_TOKENS : "tiene sesión"
    RW_REFRESH_TOKENS ||--o| RW_REFRESH_TOKENS : "reemplazado por"
    RW_CHANNELS ||--o{ RW_MESSAGE_READS : "se lee en"
    RW_USERS ||--o{ RW_MESSAGE_READS : "lee"
    RW_MESSAGES ||--o| RW_MESSAGE_READS : "último leído"

    RW_USERS {
        uuid rw_user_id PK
        varchar rw_email UK
        varchar rw_password_hash
        varchar rw_full_name
        varchar rw_role "CHECK IN (ADMIN, MEMBER)"
        timestamptz rw_created_at
    }

    RW_CHANNELS {
        uuid rw_channel_id PK
        varchar rw_name UK
        boolean rw_is_private
        timestamptz rw_archived_at "NULL = activo"
        timestamptz rw_created_at
    }

    RW_CHANNEL_MEMBERS {
        uuid rw_channel_id PK_FK
        uuid rw_user_id PK_FK
        boolean rw_muted
        timestamptz rw_joined_at
    }

    RW_MESSAGES {
        uuid rw_message_id PK
        uuid rw_channel_id FK
        uuid rw_user_id FK
        text rw_content "CHECK not blank"
        vector rw_embedding "pgvector(1536)"
        tsvector rw_search_vector "mantenido por trigger"
        timestamptz rw_created_at
        timestamptz rw_deleted_at "soft delete"
    }

    RW_AI_USAGE {
        uuid rw_usage_id PK
        uuid rw_user_id FK
        int rw_prompt_tokens
        int rw_completion_tokens
        timestamptz rw_created_at
    }

    RW_REFRESH_TOKENS {
        uuid rw_token_id PK
        uuid rw_user_id FK
        varchar rw_token_hash UK
        timestamptz rw_expires_at
        timestamptz rw_revoked_at
        uuid rw_replaced_by_token_id FK "self-reference"
    }

    RW_MESSAGE_READS {
        uuid rw_channel_id PK_FK
        uuid rw_user_id PK_FK
        uuid rw_last_read_message_id FK
        timestamptz rw_last_read_at
    }
```

## Entidades y cardinalidades

| Relación | Cardinalidad | Justificación |
|---|---|---|
| `rw_users` — `rw_channel_members` — `rw_channels` | N:M (resuelta con tabla intermedia) | Un usuario pertenece a varios canales, un canal tiene varios miembros |
| `rw_channels` → `rw_messages` | 1:N | Un canal tiene muchos mensajes |
| `rw_users` → `rw_messages` | 1:N | Un usuario escribe muchos mensajes |
| `rw_users` → `rw_ai_usage` | 1:N | Cada consulta al copiloto genera un registro de consumo |
| `rw_users` → `rw_refresh_tokens` | 1:N (pero solo 1 activo) | Historial de rotación; índice único parcial garantiza un solo token activo |
| `rw_refresh_tokens` → `rw_refresh_tokens` | 1:0..1 (auto-referencia) | Cadena de rotación: cada token puede apuntar al que lo reemplazó |
| `rw_users`/`rw_channels` — `rw_message_reads` | N:M (resuelta con tabla intermedia) | Estado de lectura por usuario y por canal |

## Justificación del tipo de clave (UUID vs. serial)

Se usó `UUID` (vía `uuid_generate_v4()`) como clave primaria en todas las entidades en vez de un `SERIAL`/`BIGSERIAL` autoincremental, por:
- **No predecibilidad**: un ID secuencial permite enumerar recursos (IDOR) probando `id+1`, `id-1`; UUID no.
- **Generación distribuida**: no depende de una secuencia centralizada de la base de datos, relevante si en el futuro se escala a múltiples instancias o se migran datos entre entornos.
- **Consistencia con Postgres + pgvector**: no hay razón de rendimiento decisiva en este volumen de datos para preferir enteros; el índice B-tree sobre UUID es perfectamente viable a esta escala.

## Normalización (1FN, 2FN, 3FN)

**1FN (atomicidad, sin grupos repetidos):** cada columna almacena un único valor atómico (ej. `rw_email` es un solo correo, no una lista); no hay columnas multivaluadas. La relación "un usuario en varios canales" no se modeló como una columna `rw_channel_ids` en `rw_users`, sino como la tabla intermedia `rw_channel_members` — eliminando el grupo repetido.

**2FN (sin dependencias parciales):** en las tablas con clave primaria compuesta (`rw_channel_members`, `rw_message_reads`), todos los atributos no clave (`rw_muted`, `rw_joined_at`, `rw_last_read_at`, `rw_last_read_message_id`) dependen de la combinación completa de la clave (`rw_channel_id` + `rw_user_id`), no de una parte de ella.

**3FN (sin dependencias transitivas):** ningún atributo no clave depende de otro atributo no clave. Ejemplo aplicado: `rw_messages` no almacena `rw_channel_name` ni `rw_author_name` (eso dependería transitivamente de `rw_channel_id`/`rw_user_id`, no de la clave `rw_message_id`) — esos datos se obtienen por `JOIN` con `rw_channels`/`rw_users` (ver `rw_vw_user_conversations`).

## Reglas de negocio implícitas (ver también `database/seed/seed.json`)

- Un mensaje eliminado nunca se borra físicamente (`rw_deleted_at`, soft delete).
- Un canal con mensajes no puede eliminarse físicamente (FK `RESTRICT`); solo archivarse.
- Solo un refresh token puede estar activo por usuario a la vez (índice único parcial).
- Un usuario nuevo se une automáticamente a los canales públicos existentes (trigger `trg_auto_join_public_channels`).
- Solo un ADMIN puede eliminar un canal o gestionar (editar/eliminar) el perfil de otro usuario.
