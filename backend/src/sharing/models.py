from typing import Optional, List

from sqlalchemy import ForeignKey, Table, Column
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from storage.enums import Permission


user_sharing = Table(
    "user_sharing",
    Base.metadata,
    Column("user_id", ForeignKey("user.id"), primary_key=True),
    Column("user_sharing_id", ForeignKey("user_list_sharing.id"), primary_key=True),

)

class AbstractSharing(Base, AbstractConcreteBase):
    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    permission: Mapped[Permission]



class LinkSharing(AbstractSharing):
    __tablename__ = "link_sharing"
    hash: Mapped[Optional[str]]


class UserListSharing(AbstractSharing):
    __tablename__ = "user_list_sharing"
    members: Mapped[List["User"]] = relationship(
        "User",
        secondary=user_sharing,
        back_populates="membered_shares"
    )
    author: Mapped["User"] = relationship(
        back_populates="authored_user_list_shares"
    )