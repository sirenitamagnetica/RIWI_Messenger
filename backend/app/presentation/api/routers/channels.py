from fastapi import APIRouter, Depends, status

from app.application.use_cases.channel_use_cases import (
    AddChannelMemberUseCase,
    ArchiveChannelUseCase,
    CreateChannelUseCase,
    DeleteChannelUseCase,
    GetUserConversationsUseCase,
    MarkChannelReadUseCase,
    SetChannelMutedUseCase,
)
from app.presentation.api.dependencies import (
    CurrentActor,
    get_add_channel_member_use_case,
    get_archive_channel_use_case,
    get_create_channel_use_case,
    get_current_actor,
    get_delete_channel_use_case,
    get_mark_channel_read_use_case,
    get_set_channel_muted_use_case,
    get_user_conversations_use_case,
)
from app.presentation.api.schemas import (
    AddMemberRequest,
    ChannelResponse,
    CreateChannelRequest,
    MuteChannelRequest,
)

router = APIRouter(prefix="/channels", tags=["channels"])


@router.post("", response_model=ChannelResponse, status_code=status.HTTP_201_CREATED)
def create_channel(
    payload: CreateChannelRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: CreateChannelUseCase = Depends(get_create_channel_use_case),
):
    channel = use_case.execute(actor.id, payload.name, payload.is_private)
    return ChannelResponse(
        id=channel.id, name=channel.name, is_private=channel.is_private, created_at=channel.created_at
    )


@router.get("")
def get_conversations(
    actor: CurrentActor = Depends(get_current_actor),
    use_case: GetUserConversationsUseCase = Depends(get_user_conversations_use_case),
):
    return use_case.execute(actor.id)


@router.post("/{channel_id}/members", status_code=status.HTTP_204_NO_CONTENT)
def add_member(
    channel_id: str,
    payload: AddMemberRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: AddChannelMemberUseCase = Depends(get_add_channel_member_use_case),
):
    use_case.execute(actor.id, channel_id, payload.user_id)


@router.put("/{channel_id}/read", status_code=status.HTTP_204_NO_CONTENT)
def mark_channel_read(
    channel_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: MarkChannelReadUseCase = Depends(get_mark_channel_read_use_case),
):
    use_case.execute(actor.id, channel_id)


@router.put("/{channel_id}/archive", status_code=status.HTTP_204_NO_CONTENT)
def archive_channel(
    channel_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: ArchiveChannelUseCase = Depends(get_archive_channel_use_case),
):
    use_case.execute(actor.id, channel_id, archived=True)


@router.put("/{channel_id}/unarchive", status_code=status.HTTP_204_NO_CONTENT)
def unarchive_channel(
    channel_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: ArchiveChannelUseCase = Depends(get_archive_channel_use_case),
):
    use_case.execute(actor.id, channel_id, archived=False)


@router.put("/{channel_id}/mute", status_code=status.HTTP_204_NO_CONTENT)
def set_channel_muted(
    channel_id: str,
    payload: MuteChannelRequest,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: SetChannelMutedUseCase = Depends(get_set_channel_muted_use_case),
):
    use_case.execute(actor.id, channel_id, payload.muted)


@router.delete("/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_channel(
    channel_id: str,
    actor: CurrentActor = Depends(get_current_actor),
    use_case: DeleteChannelUseCase = Depends(get_delete_channel_use_case),
):
    use_case.execute(actor.id, channel_id)
