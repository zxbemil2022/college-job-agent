"""
对话记录 DAO
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from app.dao.base_dao import BaseDAO
from app.models.conversation import Conversation


class ConversationDAO(BaseDAO[Conversation]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Conversation)

    async def get_session_messages(self, session_id: str, limit: int = 50) -> List[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.session_id == session_id)
            .order_by(desc(Conversation.created_at))
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())[::-1]  # 倒序返回，最早的消息在前

    async def get_user_sessions(self, user_id: int, limit: int = 20) -> List[str]:
        """获取用户的会话ID列表"""
        stmt = (
            select(Conversation.session_id)
            .where(Conversation.user_id == user_id)
            .distinct()
            .order_by(desc(Conversation.created_at))
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
