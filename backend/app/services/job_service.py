"""
岗位服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.dao.job_dao import JobDAO
from app.core.exceptions import NotFoundException
from app.models.job import Job


class JobService:
    """岗位服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.job_dao = JobDAO(db)

    async def get_job(self, job_id: int) -> Job:
        job = await self.job_dao.get_by_id(job_id)
        if not job:
            raise NotFoundException("岗位不存在")
        return job

    async def search_jobs(
        self,
        keyword: Optional[str] = None,
        job_type: Optional[str] = None,
        location: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ):
        jobs = await self.job_dao.search_jobs(
            keyword=keyword, job_type=job_type, location=location, skip=skip, limit=limit
        )
        total = await self.job_dao.count(status="open")
        return {"items": jobs, "total": total, "skip": skip, "limit": limit}

    async def get_recommended_jobs(self, skip: int = 0, limit: int = 20):
        jobs = await self.job_dao.get_recommended_jobs(skip, limit)
        total = await self.job_dao.count(status="open")
        return {"items": jobs, "total": total, "skip": skip, "limit": limit}
