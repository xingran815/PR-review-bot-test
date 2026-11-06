"""Who the assistant is talking to."""

from dataclasses import dataclass
from typing import Literal

Role = Literal["member", "staff"]


@dataclass(frozen=True)
class Session:
    """Set by the front end after login; never taken from the conversation."""

    member_id: str
    role: Role = "member"

    @property
    def is_staff(self) -> bool:
        return self.role == "staff"
