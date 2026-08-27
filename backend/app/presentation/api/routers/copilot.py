from fastapi import APIRouter, Depends

from app.application.use_cases.copilot_use_cases import AskCopilotUseCase, GetAIUsageUseCase
from app.presentation.api.dependencies import (
    CurrentActor,
    get_ai_usage_use_case,
    get_ask_copilot_use_case,
    get_current_actor,
)
from app.presentation.api.schemas import CopilotAskRequest, CopilotAskResponse

router = APIRouter(prefix="/copilot", tags=["copilot"])


@router.post("/ask", response_model=CopilotAskResponse)
def ask_copilot(
    payload: CopilotAskRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: AskCopilotUseCase = Depends(get_ask_copilot_use_case),
):
    result = use_case.execute(actor.id, payload.question)
    return CopilotAskResponse(**result)


@router.get("/usage")
def get_usage(
    actor: CurrentActor = Depends(get_current_actor),
    use_case: GetAIUsageUseCase = Depends(get_ai_usage_use_case),
):
    return use_case.execute(actor.id)
