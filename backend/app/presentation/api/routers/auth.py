from fastapi import APIRouter, Depends, status

from app.application.use_cases.auth_use_cases import (
    LoginUseCase,
    LogoutUseCase,
    RefreshTokenUseCase,
    TokenPair,
)
from app.presentation.api.dependencies import (
    CurrentActor,
    get_current_actor,
    get_login_use_case,
    get_logout_use_case,
    get_refresh_use_case,
)
from app.presentation.api.schemas import LoginRequest, RefreshRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _to_token_response(result: TokenPair) -> TokenResponse:
    return TokenResponse(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        user=UserResponse(
            id=result.user.id,
            email=result.user.email,
            full_name=result.user.full_name,
            role=result.user.role,
        ),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, use_case: LoginUseCase = Depends(get_login_use_case)):
    result = use_case.execute(payload.email, payload.password)
    return _to_token_response(result)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, use_case: RefreshTokenUseCase = Depends(get_refresh_use_case)):
    result = use_case.execute(payload.refresh_token)
    return _to_token_response(result)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    actor: CurrentActor = Depends(get_current_actor),
    use_case: LogoutUseCase = Depends(get_logout_use_case),
):
    use_case.execute(actor.id)
