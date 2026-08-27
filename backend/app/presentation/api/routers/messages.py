from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.application.use_cases.message_use_cases import (
    DeleteMessageUseCase,
    EditMessageUseCase,
    GetChannelHistoryUseCase,
    SearchMessagesUseCase,
    SendMessageUseCase,
)
from app.domain.entities.message import Message
from app.presentation.api.dependencies import (
    CurrentActor,
    get_channel_history_use_case,
    get_current_actor,
    get_delete_message_use_case,
    get_edit_message_use_case,
    get_search_messages_use_case,
    get_send_message_use_case,
)
from app.presentation.api.schemas import EditMessageRequest, MessageResponse, SendMessageRequest
from app.presentation.websocket.connection_manager import manager

router = APIRouter(tags=["messages"])


def _to_response(message: Message) -> MessageResponse:
    return MessageResponse(
        id=message.id,
        channel_id=message.channel_id,
        user_id=message.user_id,
        content=message.content,
        created_at=message.created_at,
        deleted_at=message.deleted_at,
    )


@router.post(
    "/channels/{channel_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED
)
async def send_message(
    channel_id: str,
    payload: SendMessageRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: SendMessageUseCase = Depends(get_send_message_use_case),
):
    message = use_case.execute(actor.id, channel_id, payload.content)
    response = _to_response(message)
    # Push en tiempo real a los demás clientes conectados a este canal; el
    # ack "enviado" ya viaja sincrónicamente en la respuesta REST.
    await manager.broadcast(channel_id, {"type": "message.created", "message": response.model_dump(mode="json")})
    return response


@router.get("/channels/{channel_id}/messages", response_model=list[MessageResponse])
def get_history(
    channel_id: str,
    cursor_created_at: Optional[datetime] = Query(default=None),
    cursor_message_id: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    actor: CurrentActor = Depends(get_current_actor),
    use_case: GetChannelHistoryUseCase = Depends(get_channel_history_use_case),
):
    messages = use_case.execute(actor.id, channel_id, cursor_created_at, cursor_message_id, limit)
    return [_to_response(m) for m in messages]


@router.patch("/messages/{message_id}", response_model=MessageResponse)
async def edit_message(
    message_id: str,
    payload: EditMessageRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: EditMessageUseCase = Depends(get_edit_message_use_case),
):
    message = use_case.execute(actor.id, message_id, payload.content)
    response = _to_response(message)
    await manager.broadcast(
        message.channel_id, {"type": "message.updated", "message": response.model_dump(mode="json")}
    )
    return response


@router.delete("/messages/{message_id}", response_model=MessageResponse)
async def delete_message(
    message_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: DeleteMessageUseCase = Depends(get_delete_message_use_case),
):
    message = use_case.execute(actor.id, message_id)
    response = _to_response(message)
    await manager.broadcast(
        message.channel_id, {"type": "message.deleted", "message": response.model_dump(mode="json")}
    )
    return response


@router.get("/messages/search")
def search_messages(
    q: str = Query(min_length=1),
    actor: CurrentActor = Depends(get_current_actor),
    use_case: SearchMessagesUseCase = Depends(get_search_messages_use_case),
):
    return use_case.execute(actor.id, q)
