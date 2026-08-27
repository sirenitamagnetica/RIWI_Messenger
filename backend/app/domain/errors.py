class DomainError(Exception):
    """Base para errores de negocio que la capa de presentación traduce a HTTP."""


class NotAuthenticatedError(DomainError):
    pass


class PermissionDeniedError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class ValidationError(DomainError):
    pass
