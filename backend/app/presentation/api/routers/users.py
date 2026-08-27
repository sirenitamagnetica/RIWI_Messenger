from fastapi import APIRouter, Depends, status

from app.application.use_cases.user_use_cases import (
    DeleteUserUseCase,
    GetUserProfileUseCase,
    ListUsersUseCase,
    UpdateUserProfileUseCase,
)
from app.presentation.api.dependencies import (
    CurrentActor,
    get_current_actor,
    get_delete_user_use_case,
    get_list_users_use_case,
    get_update_user_profile_use_case,
    get_user_profile_use_case,
)
from app.presentation.api.schemas import UpdateProfileRequest, UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponse])
def list_users(
    actor: CurrentActor = Depends(get_current_actor),
    use_case: ListUsersUseCase = Depends(get_list_users_use_case),
):
    users = use_case.execute(actor.id)
    return [UserResponse(id=u.id, email=u.email, full_name=u.full_name, role=u.role) for u in users]


@router.get("/{user_id}", response_model=UserResponse)
def get_profile(
    user_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: GetUserProfileUseCase = Depends(get_user_profile_use_case),
):
    user = use_case.execute(actor.id, user_id)
    return UserResponse(id=user.id, email=user.email, full_name=user.full_name, role=user.role)


@router.patch("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_profile(
    user_id: str,
    payload: UpdateProfileRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: UpdateUserProfileUseCase = Depends(get_update_user_profile_use_case),
):
    use_case.execute(actor.id, user_id, payload.full_name)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: DeleteUserUseCase = Depends(get_delete_user_use_case),
):
    use_case.execute(actor.id, user_id)
