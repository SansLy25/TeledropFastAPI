from typing import TypeVar, Type
from sqlalchemy.ext.asyncio import AsyncSession
from core.db import Base


model_type = TypeVar("model_type", bound=Base)


class BaseService:
    model: Type[model_type]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, object_id: int) -> model_type | None:
        return await self.session.get(self.model, object_id)

    async def delete(self, instance: model_type):
        await self.session.delete(instance)
        await self.session.commit()