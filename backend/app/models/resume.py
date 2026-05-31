"""
简历模型
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class ResumeStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    title = Column(String(100), nullable=False, comment="简历标题")
    status = Column(SAEnum(ResumeStatus), default=ResumeStatus.DRAFT, comment="简历状态")

    # 基本信息（解析自简历文件或手动填写）
    full_name = Column(String(50), nullable=True, comment="姓名")
    email = Column(String(100), nullable=True, comment="邮箱")
    phone = Column(String(20), nullable=True, comment="电话")
    university = Column(String(100), nullable=True, comment="学校")
    major = Column(String(100), nullable=True, comment="专业")
    degree = Column(String(50), nullable=True, comment="学历：本科/硕士/博士")
    graduation_year = Column(Integer, nullable=True, comment="毕业年份")
    gpa = Column(Float, nullable=True, comment="GPA")

    # 结构化数据
    skills = Column(JSON, nullable=True, comment="技能列表")
    education = Column(JSON, nullable=True, comment="教育经历")
    internships = Column(JSON, nullable=True, comment="实习经历")
    projects = Column(JSON, nullable=True, comment="项目经历")
    awards = Column(JSON, nullable=True, comment="获奖经历")
    certifications = Column(JSON, nullable=True, comment="证书列表")
    languages = Column(JSON, nullable=True, comment="语言能力")

    # 简历原文和向量
    raw_text = Column(Text, nullable=True, comment="简历原始文本")
    embedding_vector = Column(JSON, nullable=True, comment="文本向量（用于匹配）")
    parsed_data = Column(JSON, nullable=True, comment="解析后的完整结构化数据")

    # 文件
    file_url = Column(String(500), nullable=True, comment="简历文件URL")
    file_type = Column(String(20), nullable=True, comment="文件类型：pdf/docx")

    # AI评分
    ai_score = Column(Float, nullable=True, comment="AI综合评分(0-100)")
    ai_suggestions = Column(JSON, nullable=True, comment="AI优化建议")

    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    user = relationship("User", back_populates="resumes")
    applications = relationship("Application", back_populates="resume")

    def __repr__(self):
        return f"<Resume(id={self.id}, title={self.title})>"
