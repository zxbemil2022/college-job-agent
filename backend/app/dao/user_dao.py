"""
用户 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.dao.base_dao import BaseDAO
from app.models.user import User


class UserDAO(BaseDAO[User]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, User)

    async def get_by_email(self, email: str) -> User | None:
        return await self.find_by(email=email)

    async def get_by_username(self, username: str) -> User | None:
        return await self.find_by(username=username)
