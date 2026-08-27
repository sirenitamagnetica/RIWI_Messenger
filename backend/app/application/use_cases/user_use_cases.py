from app.domain.entities.user import User
from app.domain.errors import NotFoundError, ValidationError
from app.domain.interfaces.user_repository import UserRepository


class GetUserProfileUseCase:
    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def execute(self, actor_id: str, user_id: str) -> User:
        user = self._user_repo.get_profile(actor_id, user_id)
        if user is None:
            raise NotFoundError(f"Usuario {user_id} no encontrado")
        return user


class UpdateUserProfileUseCase:
    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def execute(self, actor_id: str, user_id: str, full_name: str) -> None:
        if not full_name or not full_name.strip():
            raise ValidationError("El nombre no puede estar vacío")
        self._user_repo.update_profile(actor_id, user_id, full_name.strip())


class DeleteUserUseCase:
    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def execute(self, actor_id: str, user_id: str) -> None:
        self._user_repo.delete(actor_id, user_id)


class ListUsersUseCase:
    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def execute(self, actor_id: str) -> list[User]:
        return self._user_repo.list_all(actor_id)
