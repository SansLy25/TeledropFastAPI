import uuid
from typing import List, Optional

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

    author_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    folder_id: Mapped[Optional[int]] = mapped_column(ForeignKey("folder.id"))
    file_id: Mapped[Optional[int]] = mapped_column(ForeignKey("file.id"))
    permission: Mapped[Permission]


class LinkSharing(AbstractSharing):
    __tablename__ = "link_sharing"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    author: Mapped["User"] = relationship(
        back_populates="authored_link_shares",
    )

    folder: Mapped["Folder"] = relationship(
        back_populates="link_shares"
    )

    file: Mapped["File"] = relationship(
        back_populates="link_shares"
    )


class UserListSharing(AbstractSharing):
    __tablename__ = "user_list_sharing"

    id: Mapped[int] = mapped_column(primary_key=True)

    members: Mapped[List["User"]] = relationship(
        secondary=user_sharing,
        back_populates="membered_list_shares",
        lazy="selectin",
    )

    author: Mapped["User"] = relationship(
        "User",
        back_populates="authored_user_list_shares",
        lazy="selectin",
    )

    folder: Mapped["Folder"] = relationship(
        back_populates="list_shares"
    )

    file: Mapped["File"] = relationship(
        back_populates="list_shares"
    )

    invites: Mapped[List["SharingInvite"]] = relationship(
        back_populates="sharing"
    )


class SharingInvite(Base):
    __tablename__ = "sharing_invite"

    id: Mapped[int] = mapped_column(primary_key=True)
    sharing_id: Mapped[int] = mapped_column(ForeignKey("user_list_sharing.id"))
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    sharing: Mapped["UserListSharing"] = relationship(
        back_populates="invites"
    )

    user_to: Mapped["User"] = relationship(
        back_populates="sharing_invites"
    )