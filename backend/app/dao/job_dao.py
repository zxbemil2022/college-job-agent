"""
岗位 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from app.dao.base_dao import BaseDAO
from app.models.job import Job, JobStatus


class JobDAO(BaseDAO[Job]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Job)

    async def search_jobs(
        self,
        keyword: Optional[str] = None,
        job_type: Optional[str] = None,
        location: Optional[str] = None,
        status: str = "open",
        skip: int = 0,
        limit: int = 20,
    ) -> List[Job]:
        stmt = select(Job).where(Job.status == status)
        if keyword:
            stmt = stmt.where(
                or_(
                    Job.title.ilike(f"%{keyword}%"),
                    Job.company.ilike(f"%{keyword}%"),
                    Job.description.ilike(f"%{keyword}%"),
                )
            )
        if job_type:
            stmt = stmt.where(Job.job_type == job_type)
        if location:
            stmt = stmt.where(Job.location.ilike(f"%{location}%"))
        stmt = stmt.offset(skip).limit(limit).order_by(Job.posted_date.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_recommended_jobs(self, skip: int = 0, limit: int = 20) -> List[Job]:
        """获取推荐岗位（按发布时间排序的开放岗位）"""
        stmt = select(Job).where(Job.status == JobStatus.OPEN).order_by(Job.posted_date.desc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
