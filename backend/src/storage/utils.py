from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from storage.models import Folder, File
from storage.service import FolderService, FileService


async def check_conflicts(parent: int | Folder, name: str,
                          session: AsyncSession):
    folder_service = FolderService(session)
    file_service = FileService(session)

    if isinstance(parent, int):
        parent = await folder_service.get(parent)

    if await folder_service.get_by_parent_and_name(
            parent, name
    ) or await file_service.get_by_parent_and_name(
        parent, name
    ):
        raise HTTPException(409,
                            "Object in this folder with this name already exists")
