from enum import Enum, auto


class Permission(Enum):
    READ = auto()
    CHANGE = auto()
    WRITE = auto()