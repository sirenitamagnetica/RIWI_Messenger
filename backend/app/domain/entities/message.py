from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Message:
    id: str
    channel_id: str
    user_id: str
    content: str
    created_at: datetime
    deleted_at: Optional[datetime] = None
