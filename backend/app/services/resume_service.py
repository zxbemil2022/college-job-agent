"""
简历服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app.dao.resume_dao import ResumeDAO
from app.core.exceptions import NotFoundException
from app.models.resume import Resume


class ResumeService:
    """简历服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.resume_dao = ResumeDAO(db)

    async def create_resume(self, user_id: int, data: Dict[str, Any]) -> Resume:
        """创建简历"""
        data["user_id"] = user_id
        return await self.resume_dao.create(**data)

    async def get_resume(self, resume_id: int) -> Resume:
        resume = await self.resume_dao.get_by_id(resume_id)
        if not resume:
            raise NotFoundException("简历不存在")
        return resume

    async def get_user_resumes(self, user_id: int, skip: int = 0, limit: int = 20):
        """获取用户简历列表"""
        resumes = await self.resume_dao.get_user_resumes(user_id, skip, limit)
        total = await self.resume_dao.count(user_id=user_id)
        return {"items": resumes, "total": total, "skip": skip, "limit": limit}

    async def update_resume(self, resume_id: int, data: Dict[str, Any]) -> Resume:
        await self.get_resume(resume_id)  # 确保存在
        return await self.resume_dao.update(resume_id, **data)

    async def delete_resume(self, resume_id: int) -> bool:
        await self.get_resume(resume_id)
        return await self.resume_dao.delete(resume_id)

    async def upload_resume_file(self, user_id: int, file_url: str, file_type: str) -> Resume:
        """上传简历文件并创建简历记录"""
        return await self.resume_dao.create(
            user_id=user_id,
            title=f"导入的简历 - {file_type.upper()}",
            file_url=file_url,
            file_type=file_type,
        )
