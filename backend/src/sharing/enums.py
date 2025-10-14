from enum import Enum, auto


class InviteStatus(Enum):
    pending: auto()
    accepted: auto()
    declined:  auto()
