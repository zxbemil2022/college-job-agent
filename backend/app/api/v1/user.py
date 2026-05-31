"""
用户路由 —— Controller层
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.dao.user_dao import UserDAO
from app.api.schemas import UserUpdateRequest, UserResponse

router = APIRouter(prefix="/api/v1/user", tags=["用户"])


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_me(user: User = Depends(get_current_active_user)):
    return user


@router.put("/me", summary="更新个人资料")
async def update_me(
    req: UserUpdateRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    dao = UserDAO(db)
    updated = await dao.update(user.id, **req.model_dump(exclude_none=True))
    return {"code": 0, "message": "更新成功", "data": updated}
