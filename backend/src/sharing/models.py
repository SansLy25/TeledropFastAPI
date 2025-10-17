from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from storage.enums import Permission


class Access(Base):
    __tablename__ = "access"

    author_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    folder_id: Mapped[Optional[int]] = mapped_column(ForeignKey("folder.id"))
    file_id: Mapped[Optional[int]] = mapped_column(ForeignKey("file.id"))
    permission: Mapped[Permission]

    id: Mapped[int] = mapped_column(primary_key=True)
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    user_to: Mapped["User"] = relationship(
        back_populates="given_accesses"
    )

    author: Mapped["User"] = relationship(
        back_populates="authored_accesses",
        lazy="selectin",
    )

    folder: Mapped[Optional["Folder"]] = relationship(
        back_populates="accesses"
    )

    file: Mapped[Optional["File"]] = relationship(
        back_populates="accesses"
    )

    def validate_target(self):
        if self.folder_id and self.file_id:
            raise ValueError(
                "Sharing cannot reference both folder and file simultaneously.")


class SharingInvite(Base):
    __tablename__ = "sharing_invite"
    id: Mapped[int] = mapped_column(primary_key=True)