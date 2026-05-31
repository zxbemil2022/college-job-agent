"""
岗位路由 —— Controller层
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.services.job_service import JobService

router = APIRouter(prefix="/api/v1/jobs", tags=["岗位"])


@router.get("", summary="搜索岗位")
async def search_jobs(
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    job_type: Optional[str] = Query(None, description="工作类型：full_time/internship/part_time/campus"),
    location: Optional[str] = Query(None, description="工作地点"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    return {"code": 0, "data": await service.search_jobs(keyword, job_type, location, skip, limit)}


@router.get("/recommended", summary="推荐岗位")
async def recommended_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    return {"code": 0, "data": await service.get_recommended_jobs(skip, limit)}


@router.get("/{job_id}", summary="岗位详情")
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    job = await service.get_job(job_id)
    return {"code": 0, "data": job}
