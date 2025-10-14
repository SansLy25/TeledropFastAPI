import uuid
from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from sharing.enums import InviteStatus
from storage.enums import Permission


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


class UserConcreteSharing(AbstractSharing):
    __tablename__ = "user_concrete_sharing"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    user_to: Mapped["User"] = relationship(
        back_populates="membered_concrete_shares"
    )

    author: Mapped["User"] = relationship(
        "User",
        back_populates="authored_concrete_shares",
        lazy="selectin",
    )

    folder: Mapped["Folder"] = relationship(
        back_populates="concrete_shares"
    )

    file: Mapped["File"] = relationship(
        back_populates="concrete_shares"
    )


class SharingInvite(Base):
    __tablename__ = "sharing_invite"

    id: Mapped[int] = mapped_column(primary_key=True)
    sharing_id: Mapped[int] = mapped_column(ForeignKey("user_list_sharing.id"))
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    status: Mapped[InviteStatus]

    sharing: Mapped["UserListSharing"] = relationship(
        back_populates="invites"
    )

    user_to: Mapped["User"] = relationship(
        back_populates="sharing_invites"
    )