"""Pruebas automatizadas contra PostgreSQL real (no mocks): validan que la
seguridad basada en membresía de canal (RLS + funciones de la base de datos)
funciona de verdad, corriendo contra el mismo Postgres que usa la aplicación.

Requisito del assessment: "Incluye mínimo dos pruebas automatizadas contra
PostgreSQL real: una para verificar que se rechaza a un usuario no miembro y
otra para confirmar que no se retorna mensajes de canales privados ajenos."
Los dos primeros tests de este archivo cubren exactamente eso; el resto son
controles adicionales para no depender de un único caso.
"""

import uuid

import pytest

from app.domain.errors import PermissionDeniedError
from app.infrastructure.repositories.channel_repository_pg import PgChannelRepository
from app.infrastructure.repositories.message_repository_pg import PgMessageRepository
from tests.seed_ids import ANDREA_ID, GENERAL_CHANNEL_ID, JUAN_ID, PROYECTO_AI_CHANNEL_ID


@pytest.fixture
def message_repo():
    return PgMessageRepository()


@pytest.fixture
def channel_repo():
    return PgChannelRepository()


def test_non_member_is_rejected_sending_to_private_channel(message_repo):
    """Requisito obligatorio #1: rechazar a un usuario no miembro.
    Juan no es miembro de 'proyecto-ai'; rw_fn_send_message debe rechazarlo
    con un error de permisos, sin insertar el mensaje."""
    with pytest.raises(PermissionDeniedError):
        message_repo.send(JUAN_ID, PROYECTO_AI_CHANNEL_ID, "intento no autorizado de Juan")


def test_non_member_does_not_see_private_channel_messages(message_repo):
    """Requisito obligatorio #2: no retornar mensajes de canales privados
    ajenos. Juan pide el historial de 'proyecto-ai': RLS debe filtrar todo,
    devolviendo una lista vacía (sin lanzar error ni revelar que existe)."""
    history = message_repo.get_channel_history(JUAN_ID, PROYECTO_AI_CHANNEL_ID, None, None, 50)
    assert history == []


def test_non_member_search_does_not_leak_private_channel_content(message_repo):
    """Extensión del requisito #2: la búsqueda tampoco debe filtrar contenido
    de canales privados ajenos, sin importar el término buscado."""
    results = message_repo.search(JUAN_ID, "confidencial")
    assert all(row["rw_channel_id"] != PROYECTO_AI_CHANNEL_ID for row in results)


def test_non_admin_cannot_delete_a_channel(channel_repo):
    """Solo un ADMIN puede eliminar un canal (validado en rw_fn_delete_channel,
    no solo en el backend); Juan es MEMBER."""
    with pytest.raises(PermissionDeniedError):
        channel_repo.delete(JUAN_ID, GENERAL_CHANNEL_ID)


def test_member_can_send_and_read_in_own_channel(message_repo):
    """Control positivo: un miembro real sí puede enviar y leer en su propio
    canal — confirma que las pruebas anteriores fallan por permisos y no por
    una conexión rota o datos semilla incorrectos."""
    content = f"mensaje de prueba automatizada {uuid.uuid4()}"
    message = message_repo.send(ANDREA_ID, GENERAL_CHANNEL_ID, content)
    try:
        assert message.content == content
        history = message_repo.get_channel_history(ANDREA_ID, GENERAL_CHANNEL_ID, None, None, 50)
        assert any(m.id == message.id for m in history)
    finally:
        # Limpieza vía soft delete (la única forma de "borrar" que expone la
        # app): no deja rastro en las consultas normales sin violar la regla
        # de prohibición de borrado físico de mensajes.
        message_repo.delete(ANDREA_ID, message.id)
