"""
认证服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.dao.user_dao import UserDAO
from app.core.security import hash_password, verify_password, create_access_token
from app.core.exceptions import ConflictException, UnauthorizedException, ValidationException


class AuthService:
    """用户认证服务"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_dao = UserDAO(db)

    async def register(self, username: str, email: str, password: str):
        """用户注册"""
        existing = await self.user_dao.get_by_email(email)
        if existing:
            raise ConflictException("该邮箱已被注册")

        existing = await self.user_dao.get_by_username(username)
        if existing:
            raise ConflictException("该用户名已被使用")

        if len(password) < 6:
            raise ValidationException("密码长度不能少于6位")

        user = await self.user_dao.create(
            username=username,
            email=email,
            hashed_password=hash_password(password),
        )
        token = create_access_token({"sub": str(user.id)})
        return {"user": user, "access_token": token, "token_type": "bearer"}

    async def login(self, username: str, password: str):
        """用户登录"""
        user = await self.user_dao.get_by_username(username)
        if not user:
            user = await self.user_dao.get_by_email(username)

        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("用户名或密码错误")

        if not user.is_active:
            raise UnauthorizedException("账户已被禁用")

        token = create_access_token({"sub": str(user.id)})
        return {"user": user, "access_token": token, "token_type": "bearer"}
