"""
大学生专属 Skill —— 面向大学生求职的核心Skill（接入 LLM）

4个专属Skill：简历优化、面试模拟、Offer对比、求职规划
"""
from typing import Dict, Any
from app.skills.base_skill import BaseSkill, SkillMeta, SkillCategory
from app.core.llm import get_llm_client, SYSTEM_PROMPTS


class ResumeOptimizeSkill(BaseSkill):
    """简历优化Skill —— AI驱动的简历质量提升"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="resume_optimize",
            display_name="简历优化",
            description="AI驱动简历智能优化：STAR法则改写、关键词增强、内容润色、综合评分",
            version="2.1.0",
            category=SkillCategory.COLLEGE,
            tags=["简历", "优化", "AI", "大学生"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_id = context.get("user_id")
        message = context.get("message", "")
        db_session = context.get("db_session")

        # 提取简历内容（用户消息中可能包含简历文本）
        resume_text = message
        target_job = ""
        if "岗位" in message or "目标" in message:
            parts = message.split("岗位", 1)
            if len(parts) > 1:
                target_job = parts[1].strip("：: ")

        user_prompt = f"请优化以下简历内容：\n\n{resume_text}"
        if target_job:
            user_prompt += f"\n\n目标岗位：{target_job}"

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["resume_optimize"],
            max_tokens=2048,
        )

        return {
            "success": True,
            "data": {
                "skill": "resume_optimize",
                "optimized_content": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "简历优化完成",
        }


class InterviewMockSkill(BaseSkill):
    """面试模拟Skill —— 多类型AI面试模拟"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="interview_mock",
            display_name="面试模拟",
            description="真实面试场景模拟：技术面、HR面、群面、案例面，AI即时反馈与评分",
            version="2.1.0",
            category=SkillCategory.COLLEGE,
            tags=["面试", "模拟", "AI", "练习"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_id = context.get("user_id")
        message = context.get("message", "")
        # 检查是否有历史对话（多轮面试）
        conversation_history = context.get("conversation_history", [])

        # 判断面试类型
        interview_type = "技术面试"
        msg_lower = message.lower()
        if "hr" in msg_lower or "人事" in msg_lower:
            interview_type = "HR面试"
        elif "群面" in msg_lower or "小组" in msg_lower:
            interview_type = "群面"
        elif "案例" in msg_lower or "case" in msg_lower:
            interview_type = "案例分析面试"

        # 构建面试上下文
        is_first_question = len(conversation_history) == 0
        history_text = ""
        if conversation_history:
            history_text = "\n".join(
                [f"{'候选人' if h['role']=='user' else '面试官'}: {h['content']}"
                 for h in conversation_history[-6:]]
            )

        if is_first_question:
            user_prompt = f"""开始一场{interview_type}。请先简要介绍面试流程，然后提出第一个面试问题。
候选人背景：大学应届毕业生，计算机相关专业。"""
        else:
            user_prompt = f"""继续{interview_type}。以下是之前的对话：
{history_text}

候选人的最新回答：{message}

请根据候选人的回答：
1. 给出简短评价（好的方面和需改进的方面）
2. 提出下一个面试问题（或如果面试该结束了就给出总结）"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["interview_mock"],
            max_tokens=1024,
        )

        return {
            "success": True,
            "data": {
                "skill": "interview_mock",
                "interview_type": interview_type,
                "content": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": f"{interview_type}模拟中",
        }


class OfferCompareSkill(BaseSkill):
    """Offer对比Skill —— 多维度Offer分析决策"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="offer_compare",
            display_name="Offer对比",
            description="多维度Offer对比分析：薪资结构、公司前景、成长空间、城市生活成本、福利文化",
            version="2.1.0",
            category=SkillCategory.COLLEGE,
            tags=["Offer", "对比", "决策", "求职"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_id = context.get("user_id")
        message = context.get("message", "")

        user_prompt = f"""请帮我分析对比以下Offer信息：

{message}

请从薪资待遇、公司前景、成长空间、工作生活平衡、团队文化五个维度进行详细对比，
给出综合推荐和决策建议。"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["offer_compare"],
            max_tokens=2048,
        )

        return {
            "success": True,
            "data": {
                "skill": "offer_compare",
                "analysis": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "Offer对比分析完成",
        }


class CareerPlanSkill(BaseSkill):
    """求职规划Skill —— 个性化职业发展路径规划"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="career_plan",
            display_name="求职规划",
            description="基于专业、兴趣、行业趋势的个性化职业规划：短期行动计划、中长期发展路径、技能提升方案",
            version="2.1.0",
            category=SkillCategory.COLLEGE,
            tags=["规划", "职业", "发展", "学习"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_id = context.get("user_id")
        message = context.get("message", "")

        user_prompt = f"""请根据以下信息，为这位大学生做求职规划：

{message}

请给出具体、可执行的规划建议，分短期(3个月)、中期(1-3年)、长期(5年)三个阶段。"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["career_plan"],
            max_tokens=2048,
        )

        return {
            "success": True,
            "data": {
                "skill": "career_plan",
                "plan": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "求职规划完成",
        }
