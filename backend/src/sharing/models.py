from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from storage.enums import Permission
from storage.models import FileSystemObject


class Access(Base):
    __tablename__ = "access"

    author_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    file_system_object_id: Mapped[int] = mapped_column(ForeignKey("file_system_object.id"))
    permission: Mapped[Permission]

    id: Mapped[int] = mapped_column(primary_key=True)
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    user_to: Mapped["User"] = relationship(
        foreign_keys=[user_to_id],
        back_populates="given_accesses"
    )

    author: Mapped["User"] = relationship(
        foreign_keys=[author_id],
        back_populates="authored_accesses",
        lazy="selectin",
    )

    file_system_object: Mapped[Optional["FileSystemObject"]] = relationship(
        back_populates="accesses"
    )


class SharingInvite(Base):
    __tablename__ = "sharing_invite"
    id: Mapped[int] = mapped_column(primary_key=True)