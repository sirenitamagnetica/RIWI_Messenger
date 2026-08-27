# RIWI Internal Messenger

Plataforma de mensajería interna para RIWI Co., con copiloto de IA (RAG)
restringido por permisos reales a nivel de base de datos.

Assessment Empleabilidad — Cohorte 6.

## Stack

FastAPI (Python 3.12) · PostgreSQL 16 + pgvector · React + Vite + Tailwind ·
OpenAI (embeddings + chat) · Docker Compose.

Ver `ARCHITECTURE.md` para el detalle de las capas y `docs/ERD.md` para el
modelo de datos.

## Requisitos

- Docker Desktop (o Docker Engine + Compose v2)
- Una API key de OpenAI (para el copiloto — el resto de la app funciona sin ella)

## 1. Configuración

```bash
cp .env.example .env
```

Edita `.env` y completa:
- `POSTGRES_PASSWORD`, `APP_DB_PASSWORD` — cualquier contraseña propia (no dejar el placeholder)
- `JWT_SECRET_KEY`, `JWT_REFRESH_SECRET` — genera valores propios:
  ```bash
  python3 -c "import secrets; print(secrets.token_hex(32))"
  ```
- `OPENAI_API_KEY` — tu API key real (necesaria para el copiloto)

`.env` está en `.gitignore`; nunca se commitea. `.env.example` no contiene
secretos reales — `docker-compose.yml` falla explícitamente si `.env` no
define las contraseñas (no hay defaults inseguros).

## 2. Levantar todo

```bash
docker compose up -d --build
```

Levanta 3 contenedores: `rw_postgres_db` (Postgres 16 + pgvector),
`rw_backend` (FastAPI, puerto `8000`), `rw_frontend` (React servido por
nginx, puerto `5173`).

## 3. Migraciones, funciones, políticas y seed

```bash
./init_db.sh
```

Aplica, en orden y de forma idempotente (se puede volver a correr sin
romper nada): migraciones → funciones → políticas RLS → vistas →
procedimientos → triggers → datos semilla. Todo desde los archivos reales
en `database/` — este script no duplica DDL inline.

## 4. Usar la app

- Frontend: http://localhost:5173
- API / Swagger: http://localhost:8000/docs
- WebSocket: `ws://localhost:8000/ws/channels/{channel_id}?token=...`

### Usuarios de demo (seed)

| Correo | Contraseña | Rol |
|---|---|---|
| `andrea@riwi.io` | `Riwi123!` | ADMIN |
| `juan@riwi.io` | `Riwi123!` | MEMBER |

Andrea es miembro de `general` y `proyecto-ai` (privado); Juan solo de
`general` — útil para probar en vivo que el copiloto y la búsqueda no
filtran contenido del canal privado a Juan.

## 5. Correr los tests

```bash
docker compose exec backend pytest tests/ -v
```

5 pruebas contra el PostgreSQL real del contenedor (sin mocks):
rechazo a no-miembro enviando mensajes, no fuga de mensajes de canal
privado ajeno (ni en historial ni en búsqueda), solo ADMIN puede eliminar
canales, y un control positivo (miembro real sí puede operar en su canal).

## 6. Variables de entorno relevantes

Ver `.env.example` para la lista completa. Las más importantes:

| Variable | Para qué |
|---|---|
| `OPENAI_API_KEY` | Copiloto (embeddings + chat) |
| `SYSTEM_PROMPT_VERSION` | Versión activa del system prompt del copiloto (`v1`…`v6`, ver `DECISIONS.md`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS` | Vida de los JWT |
| `BACKEND_PORT` / `FRONTEND_PORT` | Puertos publicados en el host, por si `8000`/`5173` ya están en uso |

## Estructura del repositorio

```
backend/         FastAPI, Clean Architecture (domain/application/infrastructure/presentation)
frontend/        React + Vite + Tailwind
database/        migrations/ functions/ policies/ procedures/ triggers/ views/ queries/ seed/
docs/            ERD, evidencias, seed.json
init_db.sh       aplica todo el esquema desde los archivos de database/
docker-compose.yml
ARCHITECTURE.md  capas, patrones, flujos de auth/RAG/tiempo real
DECISIONS.md     recortes de MVP y decisiones de diseño justificadas
```

## Apagar todo

```bash
docker compose down        # conserva los datos (volumen pgdata)
docker compose down -v     # borra también el volumen (empieza de cero)
```

---

# RIWI Internal Messenger (English)

Internal messaging platform for RIWI Co., with an AI copilot (RAG) restricted
by real database-level permissions.

Employability Assessment — Cohort 6.

## Stack

FastAPI (Python 3.12) · PostgreSQL 16 + pgvector · React + Vite + Tailwind ·
OpenAI (embeddings + chat) · Docker Compose.

See `ARCHITECTURE.md` for the layer breakdown and `docs/ERD.md` for the data
model.

## Requirements

- Docker Desktop (or Docker Engine + Compose v2)
- An OpenAI API key (for the copilot — the rest of the app works without it)

## 1. Configuration

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `POSTGRES_PASSWORD`, `APP_DB_PASSWORD` — any password of your own (don't leave the placeholder)
- `JWT_SECRET_KEY`, `JWT_REFRESH_SECRET` — generate your own values:
  ```bash
  python3 -c "import secrets; print(secrets.token_hex(32))"
  ```
- `OPENAI_API_KEY` — your real API key (required for the copilot)

`.env` is in `.gitignore`; it is never committed. `.env.example` contains no
real secrets — `docker-compose.yml` fails explicitly if `.env` doesn't define
the passwords (no insecure defaults).

## 2. Bring everything up

```bash
docker compose up -d --build
```

Starts 3 containers: `rw_postgres_db` (Postgres 16 + pgvector), `rw_backend`
(FastAPI, port `8000`), `rw_frontend` (React served by nginx, port `5173`).

## 3. Migrations, functions, policies and seed

```bash
./init_db.sh
```

Applies, in order and idempotently (safe to re-run): migrations → functions
→ RLS policies → views → stored procedures → triggers → seed data. All from
the real files under `database/` — this script never duplicates inline DDL.

## 4. Using the app

- Frontend: http://localhost:5173
- API / Swagger: http://localhost:8000/docs
- WebSocket: `ws://localhost:8000/ws/channels/{channel_id}?token=...`

### Demo users (seed)

| Email | Password | Role |
|---|---|---|
| `andrea@riwi.io` | `Riwi123!` | ADMIN |
| `juan@riwi.io` | `Riwi123!` | MEMBER |

Andrea is a member of `general` and `proyecto-ai` (private); Juan is only a
member of `general` — useful for live-testing that the copilot and search
never leak private-channel content to Juan.

## 5. Running the tests

```bash
docker compose exec backend pytest tests/ -v
```

5 tests against the container's real PostgreSQL (no mocks): a non-member is
rejected when sending messages, no private-channel message leakage (neither
in history nor in search), only an ADMIN can delete channels, and a positive
control (a real member can operate in their own channel).

## 6. Relevant environment variables

See `.env.example` for the full list. The most important ones:

| Variable | What it's for |
|---|---|
| `OPENAI_API_KEY` | Copilot (embeddings + chat) |
| `SYSTEM_PROMPT_VERSION` | Active version of the copilot's system prompt (`v1`…`v6`, see `DECISIONS.md`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS` | JWT lifetimes |
| `BACKEND_PORT` / `FRONTEND_PORT` | Ports published on the host, in case `8000`/`5173` are already taken |

## Repository structure

```
backend/         FastAPI, Clean Architecture (domain/application/infrastructure/presentation)
frontend/        React + Vite + Tailwind
database/        migrations/ functions/ policies/ procedures/ triggers/ views/ queries/ seed/
docs/            ERD, evidence, seed.json
init_db.sh       applies the whole schema from the files under database/
docker-compose.yml
ARCHITECTURE.md  layers, patterns, auth/RAG/realtime flows
DECISIONS.md     MVP scope cuts and justified design decisions
```

## Shutting everything down

```bash
docker compose down        # keeps the data (pgdata volume)
docker compose down -v     # also deletes the volume (start from scratch)
```
