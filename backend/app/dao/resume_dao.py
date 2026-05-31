"""
简历 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.dao.base_dao import BaseDAO
from app.models.resume import Resume


class ResumeDAO(BaseDAO[Resume]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Resume)

    async def get_user_resumes(self, user_id: int, skip: int = 0, limit: int = 20) -> List[Resume]:
        return await self.find_all_by(skip=skip, limit=limit, user_id=user_id)

    async def get_active_resume(self, user_id: int) -> Resume | None:
        return await self.find_by(user_id=user_id, status="active")
