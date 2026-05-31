"""
基础 Skill —— 复用原招聘管理系统核心能力（接入 LLM）

5个基础Skill：简历解析、人岗匹配、面试题生成、评估报告、沟通邮件
"""
from typing import Dict, Any
from app.skills.base_skill import BaseSkill, SkillMeta, SkillCategory
from app.core.llm import get_llm_client, SYSTEM_PROMPTS


class ResumeParseSkill(BaseSkill):
    """简历解析Skill —— 从文本提取结构化信息"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="resume_parse",
            display_name="简历解析",
            description="智能解析简历文本，提取结构化信息：基本信息、教育经历、实习经历、项目经验、技能标签",
            version="1.1.0",
            category=SkillCategory.BASIC,
            tags=["简历", "解析", "NLP", "信息提取"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": f"请从以下文本提取简历结构化信息：\n\n{message}"}],
            system_prompt=SYSTEM_PROMPTS["resume_parse"],
            max_tokens=1024,
            temperature=0.1,  # 低温度以获得更确定性的JSON输出
        )

        # 尝试解析 JSON
        import json
        parsed = None
        try:
            content = response.content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1].rsplit("\n", 1)[0]
            parsed = json.loads(content)
        except Exception:
            parsed = {"raw_text": message, "error": "JSON解析失败，请检查输入格式"}

        return {
            "success": True,
            "data": {
                "skill": "resume_parse",
                "parsed": parsed,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "简历解析完成",
        }


class JobMatchSkill(BaseSkill):
    """人岗匹配Skill —— 计算简历与岗位匹配度"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="job_match",
            display_name="人岗匹配",
            description="基于技能、学历、经验等多维度的智能人岗匹配算法，输出匹配度评分和差距分析",
            version="1.1.0",
            category=SkillCategory.BASIC,
            tags=["匹配", "推荐", "AI评分"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        # 尝试从数据库获取简历和岗位信息
        resume_text = context.get("resume_text", "")
        job_text = context.get("job_text", "")

        if not resume_text:
            resume_text = "请用户提供简历内容"
        if not job_text:
            job_text = "请用户提供目标岗位描述"

        user_prompt = f"""请分析以下候选人与岗位的匹配度：

【候选人简历】
{resume_text}

【目标岗位】
{job_text}

用户补充信息：{message}"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["job_match"],
            max_tokens=1536,
        )

        return {
            "success": True,
            "data": {
                "skill": "job_match",
                "analysis": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "人岗匹配分析完成",
        }


class InterviewQuestionSkill(BaseSkill):
    """面试题生成Skill —— 根据岗位生成针对性面试题"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="interview_question",
            display_name="面试题生成",
            description="根据目标岗位JD智能生成面试题目，支持技术面、HR面、行为面等多类题型",
            version="1.1.0",
            category=SkillCategory.BASIC,
            tags=["面试", "题目", "AI生成"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        user_prompt = f"请为以下岗位生成面试题目：\n{message}"

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=SYSTEM_PROMPTS["interview_question"],
            max_tokens=2048,
        )

        return {
            "success": True,
            "data": {
                "skill": "interview_question",
                "questions": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "面试题生成完成",
        }


class EvaluationReportSkill(BaseSkill):
    """评估报告Skill —— 生成综合求职竞争力报告"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="evaluation_report",
            display_name="评估报告",
            description="综合简历质量、面试表现、技能水平，生成求职竞争力评估报告和个性化建议",
            version="1.1.0",
            category=SkillCategory.BASIC,
            tags=["报告", "评估", "可视化"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")
        # 收集上下文中的评估数据
        skill_results = context.get("skill_results", {})
        interview_result = skill_results.get("interview_mock", {}).get("data", {})

        user_prompt = f"""请生成综合求职竞争力评估报告。

用户信息：{message}

已有的评估数据：
- 简历优化结果：{skill_results.get('resume_optimize', {}).get('data', {}).get('optimized_content', '无')[:500]}
- 面试结果：{interview_result.get('content', '无')[:500]}"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt="""你是一位求职竞争力评估专家。综合以下维度给出评估报告：
1. 简历质量（0-100分）
2. 面试能力（0-100分）
3. 技能水平（0-100分）
4. 综合竞争力（0-100分）
给出具体的优势、不足和改进建议。""",
            max_tokens=2048,
        )

        return {
            "success": True,
            "data": {
                "skill": "evaluation_report",
                "report": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "评估报告生成完成",
        }


class CommunicationEmailSkill(BaseSkill):
    """沟通邮件Skill —— 生成求职相关邮件"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="communication_email",
            display_name="沟通邮件",
            description="智能生成求职相关邮件：求职信、感谢信、跟进邮件、薪资谈判邮件等",
            version="1.1.0",
            category=SkillCategory.BASIC,
            tags=["邮件", "沟通", "模板"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        user_prompt = f"""请根据以下信息生成一封专业的求职邮件：
{message}

请生成完整的邮件，包括主题、称呼、正文、落款。"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt="你是一位商务沟通专家，擅长撰写专业的求职相关邮件。邮件要礼貌、简洁、有针对性。",
            max_tokens=1024,
        )

        return {
            "success": True,
            "data": {
                "skill": "communication_email",
                "email_content": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "邮件生成完成",
        }
