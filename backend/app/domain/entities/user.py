from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: str
    email: str
    full_name: str
    role: str
    password_hash: str
