"""
Skill 系统初始化 —— 注册所有Skill

当此模块被导入时，自动注册全部13个Skill到注册表
"""
from app.skills.skill_registry import SkillRegistry
from app.skills.base_skill import BaseSkill, SkillMeta, SkillCategory, SkillStatus

# 基础Skill（复用原有5个）
from app.skills.basic_skills import (
    ResumeParseSkill,
    JobMatchSkill,
    InterviewQuestionSkill,
    EvaluationReportSkill,
    CommunicationEmailSkill,
)

# 大学生专属Skill（4个）
from app.skills.college_skills import (
    ResumeOptimizeSkill,
    InterviewMockSkill,
    OfferCompareSkill,
    CareerPlanSkill,
)

# 通用工具Skill（4个）
from app.skills.utility_skills import (
    WebSearchSkill,
    FileProcessorSkill,
    EmailSenderSkill,
    DataVisualizerSkill,
)


def create_skill_registry() -> SkillRegistry:
    """创建并初始化Skill注册表 — 注册全部13个Skill"""
    registry = SkillRegistry()

    # 基础Skill
    registry.register(ResumeParseSkill())
    registry.register(JobMatchSkill())
    registry.register(InterviewQuestionSkill())
    registry.register(EvaluationReportSkill())
    registry.register(CommunicationEmailSkill())

    # 大学生专属Skill
    registry.register(ResumeOptimizeSkill())
    registry.register(InterviewMockSkill())
    registry.register(OfferCompareSkill())
    registry.register(CareerPlanSkill())

    # 通用工具Skill
    registry.register(WebSearchSkill())
    registry.register(FileProcessorSkill())
    registry.register(EmailSenderSkill())
    registry.register(DataVisualizerSkill())

    return registry


__all__ = [
    "SkillRegistry", "BaseSkill", "SkillMeta", "SkillCategory", "SkillStatus",
    "create_skill_registry",
]
