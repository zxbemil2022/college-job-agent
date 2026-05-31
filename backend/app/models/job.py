"""
岗位/职位模型
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class JobType(str, enum.Enum):
    FULL_TIME = "full_time"
    INTERNSHIP = "internship"
    PART_TIME = "part_time"
    CAMPUS = "campus"


class JobStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    EXPIRED = "expired"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, index=True, comment="岗位名称")
    company = Column(String(200), nullable=False, index=True, comment="公司名称")
    company_logo = Column(String(500), nullable=True, comment="公司Logo URL")
    company_size = Column(String(50), nullable=True, comment="公司规模")
    company_industry = Column(String(100), nullable=True, comment="公司行业")

    job_type = Column(SAEnum(JobType), default=JobType.FULL_TIME, comment="工作类型")
    status = Column(SAEnum(JobStatus), default=JobStatus.OPEN, comment="岗位状态")

    # 职位详情
    department = Column(String(100), nullable=True, comment="部门")
    location = Column(String(100), nullable=True, index=True, comment="工作地点")
    salary_min = Column(Integer, nullable=True, comment="薪资下限")
    salary_max = Column(Integer, nullable=True, comment="薪资上限")
    salary_unit = Column(String(10), default="月", comment="薪资单位：月/年/日")
    experience_required = Column(String(50), nullable=True, comment="经验要求：应届生/1-3年/3-5年")
    education_required = Column(String(50), nullable=True, comment="学历要求")
    headcount = Column(Integer, default=1, comment="招聘人数")

    # 职位描述
    description = Column(Text, nullable=True, comment="职位描述")
    requirements = Column(JSON, nullable=True, comment="任职要求（列表）")
    responsibilities = Column(JSON, nullable=True, comment="岗位职责（列表）")
    benefits = Column(JSON, nullable=True, comment="福利待遇（列表）")
    tags = Column(JSON, nullable=True, comment="标签")

    # 向量
    embedding_vector = Column(JSON, nullable=True, comment="岗位描述向量（用于匹配）")

    # 来源
    source = Column(String(50), nullable=True, comment="数据来源：crawl/manual/api")
    source_url = Column(String(500), nullable=True, comment="原始链接")

    # 时间
    posted_date = Column(DateTime, nullable=True, comment="发布日期")
    deadline = Column(DateTime, nullable=True, comment="截止日期")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    applications = relationship("Application", back_populates="job")

    def __repr__(self):
        return f"<Job(id={self.id}, title={self.title}, company={self.company})>"
