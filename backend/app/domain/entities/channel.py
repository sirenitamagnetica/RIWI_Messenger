from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Channel:
    id: str
    name: str
    is_private: bool
    created_at: datetime
