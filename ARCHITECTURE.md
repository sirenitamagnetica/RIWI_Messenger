# ARCHITECTURE.md — RIWI Internal Messenger

## Stack

| Capa | Tecnología | Motivo |
|---|---|---|
| Backend | Python 3.12 + FastAPI | REST + WebSocket + Swagger automático |
| Base de datos | PostgreSQL 16 + pgvector | Cumple PostgreSQL 15+ y permite vector DB sin servicio externo |
| Acceso a datos | psycopg 3 | SQL explícito, parametrizado, sin ORM que oculte las funciones/RLS |
| Auth | PyJWT + Argon2 | JWT + hash seguro de contraseñas |
| Frontend | React + Vite + Tailwind | MVP rápido, responsivo |
| Tiempo real | FastAPI WebSocket | Sin infraestructura adicional (sin Redis/broker) |
| IA | OpenAI SDK detrás de interfaces propias | Proveedor intercambiable (`EmbeddingProvider`, `ChatProvider`) |
| Tests | pytest, contra Postgres real | Sin mocks — valida RLS de verdad |
| Infraestructura | Docker + Docker Compose | Un comando levanta todo |

## Clean Architecture

```
backend/app/
├── domain/            ← no depende de nada externo
│   ├── entities/          (User, Channel, Message — dataclasses puras)
│   ├── interfaces/        (puertos: *Repository, EmbeddingProvider, ChatProvider)
│   └── errors.py          (errores de negocio, sin acoplar a HTTP)
├── application/       ← depende solo de domain
│   └── use_cases/         (un caso de uso = una operación de negocio)
├── infrastructure/    ← implementa las interfaces de domain
│   ├── database/          (pool psycopg, transacción con app.current_user_id)
│   ├── repositories/      (Pg*Repository: SQL parametrizado, llama funciones/vistas)
│   ├── auth/               (JWT, Argon2)
│   └── ai/                 (OpenAIEmbeddingProvider, OpenAIChatProvider, prompts versionados)
└── presentation/      ← depende de application, nunca al revés
    ├── api/               (routers FastAPI, schemas Pydantic, dependencias, manejo de errores)
    └── websocket/         (ConnectionManager, endpoint /ws)
```

**Regla de dependencias:** las flechas de importación apuntan hacia adentro.
`domain` no importa FastAPI, psycopg ni OpenAI. `application` importa `domain`
pero no `infrastructure` ni `presentation`. `infrastructure` implementa las
interfaces de `domain` (inversión de dependencias). `presentation` orquesta
todo pero no contiene lógica de negocio — solo valida entrada, invoca un caso
de uso y mapea la salida.

### Patrón aplicado: Repository + Dependency Inversion
Cada caso de uso depende de una interfaz abstracta (`MessageRepository`,
`EmbeddingProvider`, etc.), nunca de la implementación concreta. La
implementación Postgres/OpenAI se inyecta en `presentation/api/dependencies.py`.
Esto es lo que permite, por ejemplo, cambiar de OpenAI a otro proveedor de IA
escribiendo una clase nueva que implemente `ChatProvider`, sin tocar un solo
caso de uso.

### SOLID en el código
- **S**: cada `UseCase` hace una sola operación (`SendMessageUseCase`,
  `ArchiveChannelUseCase`, ...).
- **O**: nuevas versiones del system prompt se agregan como módulos nuevos
  (`system_v6.py`) sin modificar los anteriores; el registro en
  `prompts/__init__.py` selecciona la versión activa.
- **L**: cualquier implementación de `MessageRepository` es intercambiable
  sin romper los casos de uso que dependen de la interfaz.
- **I**: interfaces chicas y específicas (`EmbeddingProvider` y `ChatProvider`
  separadas, no una interfaz "AIProvider" monolítica).
- **D**: `application` depende de abstracciones (`domain/interfaces`), no de
  los detalles concretos de Postgres/OpenAI.

## Flujo de autenticación y propagación del actor

```
1. POST /auth/login → verifica Argon2 → emite JWT de acceso (15 min) +
   refresh token opaco (hash guardado en rw_refresh_tokens, 7 días).
2. Cada request protegido: FastAPI decodifica el JWT vía dependencia
   (get_current_actor) → el user_id SIEMPRE sale del token, nunca del body.
3. Cada operación de base de datos: db_transaction(actor_id) hace
   SELECT set_config('app.current_user_id', actor_id, true) al abrir la
   transacción (parametrizado, no concatenado).
4. Postgres evalúa las políticas RLS de rw_channels/rw_messages usando
   current_setting('app.current_user_id') — el filtrado de permisos ocurre
   en la base de datos, no en el código de la aplicación.
```

## Flujo del copiloto RAG

```
Mensaje enviado → SendMessageUseCase → embedding (OpenAI) → guardado en
rw_messages.rw_embedding (pgvector).

Pregunta al copiloto → AskCopilotUseCase:
  1. Embeber la pregunta.
  2. retrieve_context_for_copilot(actor_id, embedding, top_k) — corre DENTRO
     de una transacción con app.current_user_id fijado: RLS ya filtra a solo
     canales donde el actor es miembro antes de que el copiloto vea una sola
     palabra.
  3. Construir el prompt: system prompt versionado + CANALES A LOS QUE TIENE
     ACCESO (metadato) + CONTEXTO RECUPERADO (con id de cada mensaje) +
     pregunta.
  4. El modelo responde en JSON estructurado: {step, answer, used_message_ids}.
     El "step" (1-5) determina qué tipo de negativa aplicó; used_message_ids
     filtra las citas a solo lo que el modelo realmente usó.
  5. Se registra el consumo (tokens) en rw_ai_usage.
```

Ver `docs/ERD.md` para el modelo de datos completo y `DECISIONS.md` para el
detalle de por qué el prompt pasó por 6 versiones.

## Tiempo real

El envío de mensajes pasa por REST (`POST /channels/{id}/messages`), que
devuelve el ack "enviado" de forma síncrona. Después de guardar el mensaje,
el mismo endpoint hace `broadcast` a todas las conexiones WebSocket activas en
ese canal (incluyendo la del propio emisor, para reflejar el estado en todas
sus pestañas). El WebSocket es solo push de servidor a cliente — no se usa
para enviar mensajes, evitando dos rutas distintas para la misma operación.

## Manejo de errores uniforme

Toda excepción de dominio (`NotAuthenticatedError`, `PermissionDeniedError`,
`NotFoundError`, `ConflictError`, `ValidationError`) se traduce a un código
HTTP correcto y a un cuerpo de respuesta consistente:

```json
{"error": {"code": "PERMISSIONDENIED", "message": "...", "correlation_id": "..."}}
```

El `correlation_id` se genera (o se respeta si el cliente lo manda) en
`CorrelationIdMiddleware` y viaja en el header `X-Correlation-Id` de cada
respuesta, incluyendo errores 500 (que además quedan logueados en el
contenedor con ese mismo id para poder rastrearlos).

## Paginación

El historial de mensajes usa **keyset pagination** (`(created_at, message_id)`
como cursor compuesto), nunca `OFFSET` — ver `database/queries/001_required_queries.sql`,
Consulta 1.
