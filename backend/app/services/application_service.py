"""
投递服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app.dao.application_dao import ApplicationDAO
from app.core.exceptions import NotFoundException, ConflictException
from app.models.application import Application


class ApplicationService:
    """投递服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.application_dao = ApplicationDAO(db)

    async def submit_application(self, user_id: int, data: Dict[str, Any]) -> Application:
        """提交投递"""
        job_id = data.get("job_id")
        if job_id:
            existing = await self.application_dao.get_by_user_and_job(user_id, job_id)
            if existing:
                raise ConflictException("您已经投递过该岗位")
        data["user_id"] = user_id
        data["status"] = "submitted"
        return await self.application_dao.create(**data)

    async def get_user_applications(self, user_id: int, skip: int = 0, limit: int = 20):
        apps = await self.application_dao.get_user_applications(user_id, skip, limit)
        total = await self.application_dao.count(user_id=user_id)
        return {"items": apps, "total": total, "skip": skip, "limit": limit}

    async def get_application(self, application_id: int) -> Application:
        app = await self.application_dao.get_by_id(application_id)
        if not app:
            raise NotFoundException("投递记录不存在")
        return app

    async def update_application_status(self, application_id: int, status: str, notes: str = None) -> Application:
        app = await self.get_application(application_id)
        update_data = {"status": status}
        if notes:
            update_data["notes"] = notes
        return await self.application_dao.update(application_id, **update_data)
