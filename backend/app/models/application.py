"""
投递记录模型
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class ApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    SCREENING = "screening"
    WRITTEN_TEST = "written_test"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True, comment="使用的简历ID")
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True, index=True, comment="岗位ID")

    status = Column(SAEnum(ApplicationStatus), default=ApplicationStatus.DRAFT, comment="投递状态")
    cover_letter = Column(Text, nullable=True, comment="求职信/自荐信")

    # 匹配分析
    match_score = Column(Float, nullable=True, comment="人岗匹配度(0-100)")
    match_detail = Column(JSON, nullable=True, comment="匹配详情")

    # 时间线
    timeline = Column(JSON, nullable=True, comment="状态变更时间线")
    submitted_at = Column(DateTime, nullable=True, comment="投递时间")
    offer_detail = Column(JSON, nullable=True, comment="Offer详情")
    notes = Column(Text, nullable=True, comment="备注")

    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    user = relationship("User", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")
    job = relationship("Job", back_populates="applications")

    def __repr__(self):
        return f"<Application(id={self.id}, status={self.status})>"
