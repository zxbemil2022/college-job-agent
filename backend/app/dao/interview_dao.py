"""
面试 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.dao.base_dao import BaseDAO
from app.models.interview import Interview


class InterviewDAO(BaseDAO[Interview]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Interview)

    async def get_user_interviews(self, user_id: int, skip: int = 0, limit: int = 20) -> List[Interview]:
        return await self.find_all_by(skip=skip, limit=limit, user_id=user_id)
