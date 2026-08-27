# DECISIONS.md — RIWI Internal Messenger

Este documento registra las decisiones de diseño, los recortes de alcance y las
justificaciones técnicas tomadas durante el desarrollo, tal como pide el
assessment ("priorizar los requisitos del MVP, justificar recortes").

## Recortes de alcance (MVP)

| Recorte | Justificación |
|---|---|
| **Sin autorregistro de usuarios** | RIWI Internal Messenger es una herramienta interna de empresa: las cuentas las aprovisiona un administrador (vía SQL/seed), no el autorregistro público. El assessment exige login, no registro. Un usuario nuevo se une automáticamente a los canales públicos existentes (trigger `trg_auto_join_public_channels`), así que ve el mensaje de bienvenida desde el primer login sin necesitar un flujo de signup. |
| **Sin pruebas E2E con Playwright** | El assessment exige explícitamente "mínimo dos pruebas automatizadas contra PostgreSQL real" — eso está cubierto (`backend/tests/test_rls_security.py`, 5 pruebas). Playwright agrega valor pero no es requisito; se priorizó tiempo en profundizar la seguridad del RAG y el manejo de canales (archivar/silenciar/eliminar) en su lugar. |
| **Eliminar canal solo si está vacío** | Los mensajes no se pueden borrar físicamente (regla no negociable). Si se permitiera eliminar un canal con mensajes, el `ON DELETE` en cascada los borraría físicamente por la puerta de atrás. Se optó por `ON DELETE RESTRICT` en `rw_messages.rw_channel_id`: un canal con mensajes solo puede archivarse (`rw_archived_at`), nunca eliminarse; solo un canal completamente vacío puede eliminarse de verdad, y solo por un ADMIN (validado en `rw_fn_delete_channel`). |
| **Un solo refresh token activo por usuario** | Simplifica el modelo de sesión (no multi-dispositivo simultáneo) a cambio de una garantía fuerte a nivel de esquema: el índice único parcial `idx_rw_refresh_tokens_active_per_user` hace imposible tener dos tokens activos por diseño, no por disciplina de código. |
| **Token del WebSocket por query param** | El WebSocket nativo del navegador no permite mandar headers custom (no se puede adjuntar `Authorization: Bearer`). Se pasa el JWT como query param (`?token=...`) al conectar. Es una superficie de exposición conocida (puede quedar en logs de proxy/servidor) — aceptable para el MVP porque el token es de vida corta (15 min) y el WebSocket solo empuja notificaciones, no autoriza acciones de escritura (esas siempre pasan por REST con el token en el header). |
| **`top_k` alto en la recuperación del RAG (15)** | Con un corpus de demo tan chico, un `top_k` bajo dejaba fuera mensajes relevantes que competían con contenido de otros canales (encontrado probando en vivo). Sobre-recuperar es barato a esta escala; en producción con más volumen se ajustaría con un umbral de similitud real en vez de un número fijo. |
| **Nombre de BD con guion bajo por "clan"** | `bd_andrea_lizcano_nakamoto` — "nakamoto" es el clan/cohorte de Riwi, siguiendo el patrón `bd_nombre_apellido_clan` pedido. |

## Decisiones de diseño con justificación explícita

### Claves primarias: UUID en vez de enteros autoincrementales
Evita enumeración de recursos (IDOR) y no depende de una secuencia centralizada. Ver `docs/ERD.md` para el detalle completo.

### `ON DELETE` por tabla
- `rw_messages.rw_user_id` → **RESTRICT**: borrar un usuario con mensajes está bloqueado; hay que reasignar/anonimizar antes. Evita que borrar un usuario borre sus mensajes físicamente por cascada.
- `rw_messages.rw_channel_id` → **RESTRICT**: mismo razonamiento, para canales.
- `rw_channel_members.*`, `rw_refresh_tokens.rw_user_id` → **CASCADE**: son registros de membresía/sesión, no contenido protegido; no tiene sentido conservarlos huérfanos.
- `rw_message_reads.rw_last_read_message_id`, `rw_refresh_tokens.rw_replaced_by_token_id` → **SET NULL**: preservan el registro contenedor (el estado de lectura, el historial de rotación) aunque la referencia puntual deje de existir.

### RLS con "defensa en profundidad"
Cada tabla sensible (`rw_channels`, `rw_messages`) tiene políticas RLS que acotan a "miembro del canal". Encima de eso, operaciones más peligrosas (borrar canal) exigen además ser ADMIN — pero esa validación de rol vive en la función de base de datos (`rw_fn_delete_channel`), no en el backend, para que no se pueda saltar llamando directo a la base.

### Copiloto RAG: system prompt versionado, iterado en vivo
El prompt pasó por 6 versiones (`backend/app/infrastructure/ai/prompts/system_v1.py` … `v6.py`) durante pruebas reales con el usuario:
- **v1–v2**: negativa única genérica ("no tengo contexto").
- **v3**: se separó en 3 negativas explícitas (fuera de alcance / falta de permisos / contexto insuficiente), pedidas literalmente por el PDF.
- **v4–v5**: se cambió a salida estructurada en JSON (`{"step", "answer", "used_message_ids"}`) porque decidir si mostrar citas adivinando el texto de la respuesta era frágil — se encontró en pruebas que las citas aparecían incluso cuando la respuesta era una negativa, o cuando el modelo no había usado ese mensaje específico para responder.
- **v6**: se corrigió un caso límite encontrado en pruebas — preguntas sensibles sobre RIWI (ej. "¿cuánto gana el dueño?") se clasificaban como "fuera de alcance" en vez de "contexto insuficiente"; se aclaró explícitamente esa frontera en el prompt.
- **v7**: se encontraron y corrigieron dos bugs reales probando en vivo con datos de conversación real (reunión reagendada, capacitación cancelada):
  1. El contexto recuperado no incluía la fecha/hora del mensaje ni se ordenaba cronológicamente — el modelo no tenía forma de saber que un mensaje más reciente ("se reagendó para las 2pm") corrige a uno anterior ("reunión a la 1pm"). Se agregó `rw_created_at` a la consulta de recuperación, se ordena el contexto cronológicamente antes de mandarlo al prompt, y se instruyó explícitamente al modelo a darle prioridad al mensaje más reciente sobre el mismo tema.
  2. Con el corpus creciendo (~15 mensajes recuperados, de los cuales solo 2 eran relevantes a una pregunta puntual), `gpt-4o-mini` fallaba en encontrar la respuesta correcta pese a que estaba literalmente en el contexto — problema de "aguja en el pajar" del modelo rápido al combinar recuperación ruidosa con una tarea de clasificación en 5 pasos + salida JSON estructurada. Se diagnosticó de forma determinística (mismo prompt, mismo contexto, dos modelos) y se confirmó que `gpt-4o` sí resuelve el caso de forma consistente. Se cambió el modelo de chat del copiloto de `gpt-4o-mini` a `gpt-4o` — más costoso por consulta, pero esta tarea (clasificación en 5 pasos, precedencia temporal, resistencia a ruido e injection, salida JSON estricta) es más exigente que un Q&A simple y justifica el modelo más capaz. Este cambio también resolvió, como efecto secundario, el caso límite de "¿cuánto gana el dueño de RIWI?" que con `gpt-4o-mini` se clasificaba mal incluso con instrucciones explícitas.

### Estados de lectura, archivar y silenciar canales (agregado durante desarrollo)
El usuario pidió, durante la sesión, que la app tuviera buena UX de gestión de canales (crear, archivar, silenciar, eliminar) más allá de lo mínimo del PDF. Se implementó:
- Crear canal — endpoint ya exigido implícitamente por "mínimo dos procedimientos... consulta y edición" pero extendido a canales.
- Archivar/silenciar — nuevas columnas (`rw_archived_at`, `rw_muted`), sin tocar la prohibición de borrado físico.
- Eliminar — restringido a ADMIN + canal vacío (ver arriba).

### Perfil de usuario como menú desplegable, no columna fija
El PDF pide "mínimo tres zonas: conversación, copiloto y perfil". Se interpretó "zona" como una vista/funcionalidad distinta del sistema, no necesariamente una columna estática siempre visible — se implementó como un menú de avatar en el header (patrón común en Slack/Gmail) que despliega el panel de perfil al hacer click, mejorando la experiencia sin perder ninguna de las tres zonas funcionales.

## Corrección de secretos en archivos versionados
Durante la revisión final se encontraron y corrigieron dos fugas de secretos en archivos que sí se commitean a git (no en `.env`, que está en `.gitignore`):
- `docker-compose.yml` tenía las contraseñas reales de Postgres como valor por *default* si `.env` faltaba — se cambiaron a variables obligatorias (`${VAR:?mensaje de error}`).
- `database/policies/001_rls_policies.sql` tenía la contraseña del rol `rw_app_user` escrita en texto plano — se parametrizó vía variable de `psql` (`:'app_db_password'`, pasada por `init_db.sh` desde `.env`).
