"""
Skill 注册表 —— 热插拔 Skill 调度核心

功能：
1. 注册/卸载 Skill
2. 按意图路由 Skill
3. 按分类获取 Skill 列表
4. 依赖检查与自动解析
"""
from typing import Dict, List, Optional, Type
from app.skills.base_skill import BaseSkill, SkillMeta, SkillCategory, SkillStatus


class SkillRegistry:
    """
    Skill 热插拔注册表

    使用方式：
    registry = SkillRegistry()
    registry.register(ResumeParseSkill())
    skill = registry.get_skill("resume_parse")
    result = await skill.execute(context)
    """

    def __init__(self):
        self._skills: Dict[str, BaseSkill] = {}

    # ── 注册与卸载 ──────────────────────────────────

    def register(self, skill: BaseSkill) -> None:
        """注册一个Skill（热插拔）"""
        meta = skill.meta
        if meta.name in self._skills:
            # 已存在则热替换
            pass
        self._skills[meta.name] = skill

    def unregister(self, skill_name: str) -> bool:
        """卸载一个Skill"""
        if skill_name in self._skills:
            del self._skills[skill_name]
            return True
        return False

    def register_all(self, skills: List[BaseSkill]) -> None:
        """批量注册"""
        for skill in skills:
            self.register(skill)

    # ── 查询 ────────────────────────────────────────

    def get_skill(self, name: str) -> Optional[BaseSkill]:
        """按名称获取Skill"""
        return self._skills.get(name)

    def get_active_skills(self) -> List[BaseSkill]:
        """获取所有活跃的Skill"""
        return [s for s in self._skills.values() if s.meta.status == SkillStatus.ACTIVE]

    def get_skills_by_category(self, category: SkillCategory) -> List[BaseSkill]:
        """按分类获取Skill"""
        return [s for s in self._skills.values() if s.meta.category == category]

    def list_skills(self) -> List[SkillMeta]:
        """列出所有已注册Skill的元数据"""
        return [s.meta for s in self._skills.values()]

    # ── 意图路由 ────────────────────────────────────

    # 意图 → Skill 映射表
    INTENT_SKILL_MAP: Dict[str, List[str]] = {
        "resume_parse":       ["resume_parse", "file_processor"],
        "resume_optimize":    ["resume_optimize", "resume_parse", "job_match"],
        "resume_create":      ["resume_optimize"],
        "interview_mock":     ["interview_mock", "interview_question"],
        "interview_question": ["interview_question", "web_search"],
        "job_search":         ["web_search", "data_visualizer"],
        "job_recommend":      ["job_match", "data_visualizer"],
        "job_match":          ["job_match", "evaluation_report"],
        "offer_compare":      ["offer_compare", "evaluation_report"],
        "career_plan":        ["career_plan", "web_search"],
    }

    def get_skills_for_intent(self, intent: str) -> List[str]:
        """根据意图获取应调用的Skill列表"""
        return self.INTENT_SKILL_MAP.get(intent, ["web_search"])

    # ── 依赖检查 ────────────────────────────────────

    def check_dependencies(self, skill_name: str) -> List[str]:
        """检查依赖是否满足，返回缺失的依赖"""
        skill = self.get_skill(skill_name)
        if not skill:
            return [skill_name]
        missing = []
        for dep in skill.meta.dependencies:
            if dep not in self._skills:
                missing.append(dep)
        return missing
