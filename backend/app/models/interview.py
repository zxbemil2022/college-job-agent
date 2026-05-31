"""
面试模型
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class InterviewType(str, enum.Enum):
    TECHNICAL = "technical"
    HR = "hr"
    GROUP = "group"
    CASE = "case"
    AI_MOCK = "ai_mock"


class InterviewStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="SET NULL"), nullable=True, comment="关联投递ID")
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True, comment="关联岗位ID")

    title = Column(String(200), nullable=False, comment="面试标题")
    interview_type = Column(SAEnum(InterviewType), default=InterviewType.AI_MOCK, comment="面试类型")
    status = Column(SAEnum(InterviewStatus), default=InterviewStatus.SCHEDULED, comment="面试状态")

    # 面试内容
    questions = Column(JSON, nullable=True, comment="面试题目列表")
    answers = Column(JSON, nullable=True, comment="回答记录")
    feedback = Column(JSON, nullable=True, comment="AI反馈（逐题）")

    # AI评估
    ai_score = Column(Float, nullable=True, comment="AI综合评分(0-100)")
    ai_summary = Column(Text, nullable=True, comment="AI总结评价")
    strengths = Column(JSON, nullable=True, comment="优势亮点")
    weaknesses = Column(JSON, nullable=True, comment="待改进点")
    tips = Column(JSON, nullable=True, comment="改进建议")

    # 时间
    scheduled_time = Column(DateTime, nullable=True, comment="预定面试时间")
    duration_minutes = Column(Integer, default=30, comment="面试时长(分钟)")
    completed_at = Column(DateTime, nullable=True, comment="完成时间")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    user = relationship("User")

    def __repr__(self):
        return f"<Interview(id={self.id}, title={self.title})>"
