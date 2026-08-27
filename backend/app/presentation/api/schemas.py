from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class RefreshRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class CreateChannelRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    is_private: bool = False


class ChannelResponse(BaseModel):
    id: str
    name: str
    is_private: bool
    created_at: datetime


class AddMemberRequest(BaseModel):
    user_id: str


class MuteChannelRequest(BaseModel):
    muted: bool


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1)


class EditMessageRequest(BaseModel):
    content: str = Field(min_length=1)


class MessageResponse(BaseModel):
    id: str
    channel_id: str
    user_id: str
    content: str
    created_at: datetime
    deleted_at: Optional[datetime] = None


class UpdateProfileRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)


class CopilotAskRequest(BaseModel):
    question: str = Field(min_length=1)


class CopilotCitation(BaseModel):
    rw_message_id: str
    rw_channel_name: str
    rw_content: str


class CopilotAskResponse(BaseModel):
    answer: str
    citations: list[CopilotCitation]
