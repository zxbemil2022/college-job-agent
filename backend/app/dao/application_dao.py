"""
投递记录 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.dao.base_dao import BaseDAO
from app.models.application import Application


class ApplicationDAO(BaseDAO[Application]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Application)

    async def get_user_applications(self, user_id: int, skip: int = 0, limit: int = 20) -> List[Application]:
        return await self.find_all_by(skip=skip, limit=limit, user_id=user_id)

    async def get_by_user_and_job(self, user_id: int, job_id: int) -> Application | None:
        return await self.find_by(user_id=user_id, job_id=job_id)
