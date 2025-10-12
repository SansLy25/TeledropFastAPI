from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from fastapi import APIRouter, HTTPException
from fastapi.params import Query

from core.db import SessionDp
from storage.dependencies import (
    FolderChangePermission,
    FolderReadPermission,
    FolderWritePermission,
    FileReadPermission,
    FileChangePermission,
    get_folder_by_permission,
)
from storage.enums import Permission
from storage.utils import check_conflicts
from storage.schemas import (
    FolderCreate,
    FolderMove,
    FolderReadSchema,
    FolderUpdate,
    RootFolderReadSchema,
    FileReadSchema,
    FileUpdate,
    FileMove,
)
from storage.service import FolderService, FileService
from users.auth import UserDp
from telegram_bot.download import telegram_download_file


storage_rt = APIRouter(prefix="/storage")


@storage_rt.get("/folders/root", tags=["Папки"])
async def get_root(session: SessionDp, user: UserDp) -> RootFolderReadSchema:
    return await FolderService(session).get_root(user)


@storage_rt.get("/folders/current", tags=["Папки"])
async def get_current_folder(user: UserDp, session: SessionDp) -> FolderReadSchema:
    return await FolderService(session).get_current_folder(user)


@storage_rt.post("/folders/{object_id}/current", tags=["Папки"])
async def set_current_folder(
    folder: FolderReadPermission, user: UserDp, session: SessionDp
) -> FolderReadSchema:
    user.current_folder = folder
    session.add(user)
    await session.commit()
    return folder


@storage_rt.post("/folders", tags=["Папки"])
async def create_folder(
    session: SessionDp,
    user: UserDp,
    folder_in: FolderCreate,
) -> FolderReadSchema:
    parent = await get_folder_by_permission(Permission.WRITE)(
        folder_in.parent_id, user, session
    )

    await check_conflicts(parent, folder_in.name, session)
    result = await FolderService(session).create(folder_in, parent)

    return result


@storage_rt.get("/folders/{object_id}", tags=["Папки"])
async def get_folder(folder: FolderReadPermission) -> FolderReadSchema:
    return folder


@storage_rt.patch("/folders/{object_id}", tags=["Папки"])
async def update_folder(
    session: SessionDp, folder: FolderChangePermission, folder_update: FolderUpdate
) -> FolderReadSchema:
    folder_service = FolderService(session)
    updated_folder = await folder_service.update(folder_update, folder)
    await folder_service.update_child_paths(updated_folder)
    return updated_folder


@storage_rt.post("/folders/{object_id}/move", tags=["Папки"])
async def move_folder(
    session: SessionDp,
    moved_folder: FolderWritePermission,
    folder_move: FolderMove,
    user: UserDp,
) -> FolderReadSchema:
    new_parent = await get_folder_by_permission(Permission.WRITE)(
        folder_move.new_parent_id, user, session
    )

    await check_conflicts(folder_move.new_parent_id, moved_folder.name, session)
    folder_service = FolderService(session)
    folder = await folder_service.move_folder(moved_folder, new_parent)
    await FolderService(session).update_child_paths(folder)
    return folder


@storage_rt.delete("/folders/{object_id}", tags=["Папки"], status_code=204)
async def delete_folder(session: SessionDp, folder: FolderChangePermission):
    await FolderService(session).delete(folder)


@storage_rt.post("/files/{object_id}/move", tags=["Файлы"])
async def move_file(
    session: SessionDp, file: FileChangePermission, file_move: FileMove, user: UserDp
):
    new_parent = await get_folder_by_permission(Permission.WRITE)(
        file_move.new_parent_id, user, session
    )
    await check_conflicts(new_parent, file.name, session)
    file_service = FileService(session)
    return await file_service.move(file, file_move.new_parent_id)


@storage_rt.post("/files/{object_id}/download", tags=["Файлы"])
async def download_file(
    session: SessionDp,
    file: FileReadPermission,
    user: UserDp,
    version: int = Query(1),
):
    try:
        await telegram_download_file(file, version, user, session)
    except TelegramBadRequest:
        raise HTTPException(404, "This version deleted from Telegram servers")
    except TelegramForbiddenError:
        raise HTTPException(403, "Bot blocked by user")


@storage_rt.get("/files/{object_id}", tags=["Файлы"])
async def get_file(file: FileReadPermission) -> FileReadSchema:
    return file


@storage_rt.patch("/files/{object_id}", tags=["Файлы"])
async def update_file(
    session: SessionDp, file: FileChangePermission, file_update: FileUpdate
) -> FileReadSchema:
    if file_update.name:
        await check_conflicts(file.parent, file_update.name, session)
    file_service = FileService(session)
    return await file_service.update(file_update, file)


@storage_rt.delete("/files/{object_id}", tags=["Файлы"], status_code=204)
async def delete_file(session: SessionDp, file: FileChangePermission):
    file_service = FileService(session)
    await file_service.delete(file)
