"""
认证路由 —— Controller层
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.auth_service import AuthService
from app.api.schemas import RegisterRequest, LoginRequest, TokenResponse

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.post("/register", response_model=TokenResponse, summary="用户注册")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """新用户注册，返回JWT令牌"""
    service = AuthService(db)
    result = await service.register(req.username, req.email, req.password)
    return TokenResponse(
        access_token=result["access_token"],
        user_id=result["user"].id,
        username=result["user"].username,
    )


@router.post("/login", response_model=TokenResponse, summary="用户登录")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """用户登录，返回JWT令牌"""
    service = AuthService(db)
    result = await service.login(req.username, req.password)
    return TokenResponse(
        access_token=result["access_token"],
        user_id=result["user"].id,
        username=result["user"].username,
    )
