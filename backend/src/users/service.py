from sqlalchemy import select
from sqlalchemy.orm import selectinload
from telegram_webapp_auth.data import WebAppUser

from storage.models import Folder
from core.service import BaseService
from users.models import User
from users.schemas import UserCreate


class UserService(BaseService):
    model = User

    async def get_by_tg_id(self, tg_id: int) -> User | None:
        stmt = (
            select(User)
            .where(User.telegram_id == tg_id)
            .options(
                selectinload(User.current_folder),
                selectinload(User.all_owned_folders)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def create(self, user_in: WebAppUser) -> User:
        telegram_id = user_in.id
        user_data = user_in.__dict__.copy()

        del user_data["id"]

        for key in user_data:
            if user_data[key] == "":
                user_data[key] = None

        user = User(
            **UserCreate.model_validate(
                {**user_data, "telegram_id": telegram_id}
            ).model_dump()
        )
        root_folder = Folder(name="", owner=user, is_root=True)

        self.session.add_all([user, root_folder])
        await self.session.commit()
        return user
