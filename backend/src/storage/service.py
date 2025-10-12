from datetime import datetime
from typing import Tuple

from sqlalchemy import select, text, func
from sqlalchemy.orm import selectinload

from core.service import BaseService
from storage.models import File, Folder, FileVersion
from storage.schemas import FolderCreate, FolderUpdate, FileUpdate
from users.models import User


class FolderService(BaseService):
    model = Folder

    async def update_child_paths(self, folder):
        query = """
        WITH RECURSIVE folder_tree AS (
            SELECT
                id,
                name,
                path,
                parent_id
            FROM
                folder
            WHERE
                id = :folder_id

            UNION ALL

            SELECT
                f.id,
                f.name,
                (ft.path || f.name || '/') AS path,
                f.parent_id
            FROM
                folder f
            JOIN
                folder_tree ft ON f.parent_id = ft.id
        )
        UPDATE folder
        SET path = ft.path
        FROM folder_tree ft
        WHERE folder.id = ft.id
          AND folder.id != :folder_id;
        """

        await self.session.execute(text(query), {"folder_id": folder.id})
        await self.session.commit()

    async def update(self, folder_update_in: FolderUpdate, folder: Folder):
        if await self.get_by_name_and_parent(folder.name, folder.parent_id):
            return
        # TODO: Добавить обработку одинаковых имен

        for key, value in folder_update_in.model_dump().items():
            setattr(folder, key, value)

        await self.session.commit()
        return folder

    async def get_for_user_owner(self, user: User, folder_id: int):
        stmt = (
            select(Folder)
            .where(Folder.owner_id == user.id)
            .where(Folder.id == folder_id)
            .options(selectinload(Folder.folders), selectinload(Folder.files))
        )

        result = await self.session.scalars(stmt)
        return result.first()

    async def get_by_parent_and_name(self, parent, name):
        stmt = (
            select(Folder)
            .where(Folder.parent_id == parent.id)
            .where(Folder.name == name)
        )
        result = await self.session.scalars(stmt)
        return result.first()

    async def create(self, folder_in: FolderCreate, parent=None):
        if parent is None:
            parent = await self.get(folder_in.parent_id)
        folder = Folder(parent=parent, **folder_in.model_dump(exclude={"parent_id"}))
        self.session.add(folder)
        await self.session.commit()
        await self.session.refresh(folder)
        return folder

    async def get(self, folder_id):
        return await self.session.get(
            Folder,
            folder_id,
            options=(selectinload(Folder.folders), selectinload(Folder.files)),
        )

    async def create_root(self, user: User):
        current_folder = await self.get_root(user)
        if not current_folder:
            folder = Folder(name="", is_root=True, owner=user)
            self.session.add(folder)
            await self.session.commit()
            return folder

        return current_folder

    async def get_root(self, user: User):
        stmt = (
            select(Folder)
            .where(Folder.owner_id == user.id)
            .where(Folder.is_root == True)
            .options(selectinload(Folder.folders), selectinload(Folder.files))
        )
        result = await self.session.scalars(stmt)
        return result.first()

    async def get_current_folder(self, user: User):
        if user.current_folder is not None:
            folder = user.current_folder
            await self.session.refresh(folder)
            return folder
        return await self.get_root(user)

    async def delete(self, folder: Folder):
        await self.session.delete(folder)
        await self.session.commit()

    async def move_folder(self, folder: Folder, new_parent: Folder):
        folder.parent = new_parent
        await self.session.commit()
        return folder


class FileService(BaseService):
    model = File

    async def get(self, file_id):
        return await self.session.get(File, file_id, options=[selectinload(File.versions)])

    async def get_count_by_parent_and_name_contains(self, parent_id: int, name: str) -> int:
        stmt = (
            select(func.count())
            .select_from(File)
            .where(File.parent_id == parent_id)
            .where(File.name.contains(name))
        )
        result = await self.session.scalar(stmt)
        return result or 0

    async def get_by_parent_and_name(self, parent: Folder, name: str) -> File:
        stmt = (
            select(File)
            .where(File.parent_id == parent.id)
            .where(File.name == name)
            .options(selectinload(File.versions))
        )
        result = await self.session.scalars(stmt)
        return result.first()

    async def create(self, telegram_file_data: dict, parent: Folder) -> File:
        if not telegram_file_data.get("name"):
            current_date = datetime.now()
            file_type = telegram_file_data["type"].split("/")[-1]
            name = f"{current_date.strftime('%Y-%m-%d_%H-%M-%S')}.{file_type}"

            count = await self.get_count_by_parent_and_name_contains(
                parent.id, name.split(".")[0]
            )

            if count > 0:
                name = (
                    f"{telegram_file_data['type'].split('/')[0]}_"
                    f"{name.split('.')[0]}_({count + 1}).{file_type}"
                )

            telegram_file_data["name"] = name

        first_version = FileVersion(
            version=1,
            telegram_file_id=telegram_file_data["telegram_file_id"],
            size=telegram_file_data["size"],
        )

        file = File(
            parent=parent,
            name=telegram_file_data["name"],
            type=telegram_file_data["type"],
            versions=[first_version],
            is_telegram_photo=telegram_file_data["is_telegram_photo"],
        )
        self.session.add(file)
        await self.session.commit()
        await self.session.refresh(file)
        return file

    async def create_new_version(self, file: File, update_data: dict) -> File:
        file.versions.append(
            FileVersion(
                version=file.versions[-1].version + 1,
                telegram_file_id=update_data["telegram_file_id"],
                size=update_data["size"],
            )
        )
        self.session.add(file)
        await self.session.commit()
        return file

    async def update_or_create(self, telegram_file_data: dict, parent: Folder) -> Tuple[str, File]:
        file = None
        if telegram_file_data["name"]:
            file = await self.get_by_parent_and_name(parent, telegram_file_data["name"])

        if file:
            return "updated", await self.create_new_version(file, telegram_file_data)

        return "created", await self.create(telegram_file_data, parent)

    async def update(self, file_update_in: FileUpdate, file: File):
        for key, value in file_update_in.model_dump().items():
            setattr(file, key, value)

        await self.session.commit()
        return file

    async def delete(self, file: File):
        await self.session.delete(file)
        await self.session.commit()

    async def move(self, file: File, new_parent_id: int):
        file.parent_id = new_parent_id
        await self.session.commit()

    async def get_version(self, file: File, version: int):
        if version < 0:
            return None

        try:
            await self.session.refresh(file)
            return file.versions[version - 1]
        except IndexError:
            return None