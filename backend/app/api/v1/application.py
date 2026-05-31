"""
投递路由 —— Controller层
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.services.application_service import ApplicationService
from app.api.schemas import ApplicationSubmitRequest, ApplicationUpdateRequest

router = APIRouter(prefix="/api/v1/applications", tags=["投递"])


@router.post("", summary="提交投递")
async def submit_application(
    req: ApplicationSubmitRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApplicationService(db)
    app = await service.submit_application(user.id, req.model_dump())
    return {"code": 0, "message": "投递成功", "data": app}


@router.get("", summary="我的投递列表")
async def list_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApplicationService(db)
    return {"code": 0, "data": await service.get_user_applications(user.id, skip, limit)}


@router.get("/{application_id}", summary="投递详情")
async def get_application(
    application_id: int,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApplicationService(db)
    app = await service.get_application(application_id)
    return {"code": 0, "data": app}


@router.put("/{application_id}/status", summary="更新投递状态")
async def update_status(
    application_id: int,
    req: ApplicationUpdateRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApplicationService(db)
    app = await service.update_application_status(application_id, req.status, req.notes)
    return {"code": 0, "message": "状态更新成功", "data": app}
