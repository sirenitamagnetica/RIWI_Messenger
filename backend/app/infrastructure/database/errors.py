import psycopg

from app.domain.errors import (
    ConflictError,
    NotAuthenticatedError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)

_SQLSTATE_MAP = {
    "28000": NotAuthenticatedError,  # invalid_authorization_specification
    "42501": PermissionDeniedError,  # insufficient_privilege
    "P0002": NotFoundError,  # no_data_found (RAISE explícito)
    "55000": ConflictError,  # object_not_in_prerequisite_state
    "22023": ValidationError,  # invalid_parameter_value
    "23503": ConflictError,  # foreign_key_violation
    "23505": ConflictError,  # unique_violation
    "23514": ValidationError,  # check_violation
}


def translate_pg_error(exc: psycopg.Error) -> Exception:
    """Traduce errores de PostgreSQL (levantados por nuestras funciones/
    procedimientos vía SQLSTATE, o por constraints) a errores de dominio que
    la capa de presentación mapea a códigos HTTP."""
    sqlstate = getattr(exc, "sqlstate", None)
    message = str(exc).split("\n")[0]
    error_cls = _SQLSTATE_MAP.get(sqlstate)
    if error_cls:
        return error_cls(message)
    return exc
