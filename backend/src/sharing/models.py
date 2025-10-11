from typing import Optional

from sqlalchemy import ForeignKey, Table, Column
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from storage.enums import Permission
from storage.models import Folder, File
from users.models import User

user_sharing = Table(
    "user_sharing",
    Base.metadata,
    Column("user_id", ForeignKey("user.id"), primary_key=True),
    Column("user_sharing_id", ForeignKey("link_sharing.id"), primary_key=True),

)


class AbstractSharing(Base, AbstractConcreteBase):
    __tablename__ = "sharing"
    author_id: Mapped[int] = mapped_column(ForeignKey("user"))
    folder_id: Mapped[Optional[int]] = mapped_column(ForeignKey("folder"))
    file_id: Mapped[Optional[int]] = mapped_column(ForeignKey("file"))
    permission: Mapped[Permission]

    @hybrid_property
    def object_type(self) -> type[File | Folder]:
        return Folder if self.folder_id else File


class LinkSharing(AbstractSharing):
    __tablename__ = "link_sharing"
    hash: Mapped[Optional[str]]


class UserSharing(AbstractSharing):
    __tablename__ = "link_sharing"
    members: Mapped[list["User"]] = relationship(
        secondary=user_sharing,
        back_populates="membered_shares"
    )