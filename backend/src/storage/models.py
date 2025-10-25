from datetime import datetime
import mimetypes
from typing import List, Optional

from sqlalchemy import ForeignKey, Integer, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from core.db import Base
from users.models import User


class FileSystemObject(Base):
    __tablename__ = "file_system_object"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String(200))
    parent_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("file_system_object.id"), nullable=True
    )
    owner_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    path: Mapped[Optional[str]] = mapped_column("path", Text, nullable=True)

    parent: Mapped[Optional["FileSystemObject"]] = relationship(
        remote_side=[id],
        back_populates="children",
    )

    owner: Mapped["User"] = relationship(
        foreign_keys=[owner_id]
    )

    children: Mapped[List["FileSystemObject"]] = relationship(
        back_populates="parent",
        cascade="all, delete-orphan",
    )

    accesses: Mapped[List["Access"]] = relationship(
        back_populates="file_system_object",
        cascade="all, delete-orphan",
    )

    object_type: Mapped[str] = mapped_column(String(50), default="folder")

    __mapper_args__ = {
        "polymorphic_on": "object_type",
        "polymorphic_identity": "base_object"
    }

    def set_parent_owner(self) -> None:
        if self.parent:
            self.owner_id = self.parent.owner_id


class Folder(FileSystemObject):
    is_root: Mapped[bool] = mapped_column(default=False)

    __mapper_args__ = {
        "polymorphic_identity": "folder"
    }


class File(FileSystemObject):
    is_telegram_photo: Mapped[bool] = mapped_column(default=False)
    type: Mapped[str] = mapped_column(String(50),
                                      default="application/octet-stream")

    versions: Mapped[List["FileVersion"]] = relationship(
        back_populates="file",
        cascade="all, delete-orphan",
        order_by="FileVersion.version",
        lazy="selectin",
    )

    __mapper_args__ = {
        "polymorphic_identity": "file"
    }

    def detect_file_type(self, filename: str) -> None:
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type is None:
            self.type = "application/octet-stream"
        else:
            self.type = mime_type

    @validates("name")
    def _update_file_type(self, key: str, name: str) -> str:
        if hasattr(self, "name") and self.name != name:
            self.detect_file_type(name)
        return name


class FileVersion(Base):
    __tablename__ = "file_version"

    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version: Mapped[int]
    telegram_file_id: Mapped[str]
    file_id: Mapped[int] = mapped_column(ForeignKey("file_system_object.id"))
    size: Mapped[Optional[int]]
    file: Mapped["File"] = relationship(back_populates="versions")


@event.listens_for(FileSystemObject, "before_insert")
def _auto_set_folder_owner(_, __, target: Folder):
    if not target.owner_id and target.parent:
        target.owner_id = target.parent.owner_id


@event.listens_for(Folder, "before_insert")
@event.listens_for(Folder, "before_update")
def _auto_set_path_folder(_, __, target: Folder):
    if target.parent:
        target.path = target.parent.path + target.name + "/"
    else:
        target.path = "/"


@event.listens_for(File, "before_insert")
@event.listens_for(File, "before_update")
def _auto_set_file_type(_, __, target: File):
    if not target.type:
        target.detect_file_type(target.name)


@event.listens_for(File, "before_insert")
@event.listens_for(File, "before_update")
def _auto_set_path_file(_, __, target: File):
    target.path = target.parent.path + target.name
