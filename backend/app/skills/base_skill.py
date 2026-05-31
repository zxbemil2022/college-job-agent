"""
Skill 基类 —— 热插拔 Skill 的抽象基类

所有 Skill 必须继承此基类并实现 execute 方法。
支持：注册、发现、热插拔、依赖管理、参数校验
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum


class SkillCategory(str, Enum):
    """Skill 分类"""
    BASIC = "basic"            # 基础Skill（复用原有）
    COLLEGE = "college"        # 大学生专属Skill
    UTILITY = "utility"        # 通用工具Skill


class SkillStatus(str, Enum):
    """Skill 状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


@dataclass
class SkillMeta:
    """Skill 元数据"""
    name: str
    display_name: str
    description: str
    version: str = "1.0.0"
    category: SkillCategory = SkillCategory.COLLEGE
    status: SkillStatus = SkillStatus.ACTIVE
    author: str = "CollegeJobAgent"
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    input_schema: Optional[Dict] = None


class BaseSkill(ABC):
    """
    Skill 抽象基类

    使用方式：
    1. 继承 BaseSkill
    2. 实现 meta 属性（返回 SkillMeta）
    3. 实现 execute 方法
    """

    @property
    @abstractmethod
    def meta(self) -> SkillMeta:
        """返回 Skill 元数据"""
        pass

    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行 Skill 逻辑

        Args:
            context: 包含 user_id, message, intent, db_session 等

        Returns:
            {"success": bool, "data": Any, "message": str}
        """
        pass

    async def validate(self, context: Dict[str, Any]) -> bool:
        """参数校验（可选覆盖）"""
        return True

    def __repr__(self):
        return f"<Skill({self.meta.name} v{self.meta.version})>"
