"""
对话记录模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    session_id = Column(String(64), nullable=False, index=True, comment="会话ID")

    role = Column(String(20), nullable=False, comment="角色：user/assistant/system")
    content = Column(Text, nullable=False, comment="消息内容")
    message_type = Column(String(20), default="text", comment="消息类型：text/image/card")

    # 意图与Agent
    intent = Column(String(50), nullable=True, comment="识别到的意图")
    agent_name = Column(String(50), nullable=True, comment="处理的Agent名称")
    skill_used = Column(String(100), nullable=True, comment="使用的Skill名称")

    # 元数据
    metadata_ = Column("metadata", JSON, nullable=True, comment="额外元数据")
    tokens_used = Column(Integer, nullable=True, comment="消耗Token数")
    response_time_ms = Column(Integer, nullable=True, comment="响应时间(毫秒)")

    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")

    # 关联
    user = relationship("User", back_populates="conversations")

    def __repr__(self):
        return f"<Conversation(id={self.id}, role={self.role}, intent={self.intent})>"
