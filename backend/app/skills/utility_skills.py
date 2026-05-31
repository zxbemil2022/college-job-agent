"""
通用工具 Skill —— 跨领域通用能力（接入 LLM）

4个工具Skill：网页搜索、文件处理、邮件发送、数据可视化
"""
from typing import Dict, Any
from app.skills.base_skill import BaseSkill, SkillMeta, SkillCategory
from app.core.llm import get_llm_client


class WebSearchSkill(BaseSkill):
    """网页搜索Skill —— 实时信息检索（LLM模拟）"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="web_search",
            display_name="网页搜索",
            description="基于LLM的智能信息检索：招聘信息、公司资讯、行业动态、薪资数据、面经分享",
            version="1.1.0",
            category=SkillCategory.UTILITY,
            tags=["搜索", "实时", "信息"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        user_prompt = f"""请搜索并整理以下信息（基于你的知识库给出最新可用信息）：

查询内容：{message}

请给出有结构的信息汇总，如果涉及具体公司或数据请标注来源。"""

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt="你是一个信息检索助手，擅长整理和汇总各类求职相关信息。请基于你的知识库给出有用的信息。",
            max_tokens=1536,
        )

        return {
            "success": True,
            "data": {
                "skill": "web_search",
                "results": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "搜索完成",
        }


class FileProcessorSkill(BaseSkill):
    """文件处理Skill —— 文档解析与转换"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="file_processor",
            display_name="文件处理",
            description="简历文件解析、格式转换、文本提取",
            version="1.1.0",
            category=SkillCategory.UTILITY,
            tags=["文件", "解析", "转换"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")
        raw_text = context.get("raw_text", "")

        # 如果有原始文本，尝试提取结构化信息
        text_to_process = raw_text or message

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": f"请解析并整理以下文本内容：\n\n{text_to_process[:4000]}"}],
            system_prompt="你是文档处理专家，擅长从非结构化文本中提取关键信息并归纳整理。",
            max_tokens=1536,
        )

        return {
            "success": True,
            "data": {
                "skill": "file_processor",
                "processed": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "文件处理完成",
        }


class EmailSenderSkill(BaseSkill):
    """邮件发送Skill —— 求职邮件管理"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="email_sender",
            display_name="邮件发送",
            description="求职邮件生成与发送：模板邮件、个性化定制",
            version="1.1.0",
            category=SkillCategory.UTILITY,
            tags=["邮件", "发送", "沟通"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": f"请根据以下要求生成邮件：\n{message}"}],
            system_prompt="你是一位商务邮件撰写专家。生成专业、礼貌、简洁的邮件，包含完整的主题、称呼、正文和落款。",
            max_tokens=1024,
        )

        return {
            "success": True,
            "data": {
                "skill": "email_sender",
                "email": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
                "sent": False,  # 实际发送需要用户确认
            },
            "message": "邮件已生成，请确认后发送",
        }


class DataVisualizerSkill(BaseSkill):
    """数据可视化Skill —— 求职数据图表展示"""

    @property
    def meta(self) -> SkillMeta:
        return SkillMeta(
            name="data_visualizer",
            display_name="数据可视化",
            description="求职数据分析和可视化建议：薪资分布、技能热力图、匹配度雷达图、投递进度",
            version="1.1.0",
            category=SkillCategory.UTILITY,
            tags=["可视化", "图表", "数据"],
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        message = context.get("message", "")

        llm = get_llm_client()
        response = await llm.chat(
            messages=[{"role": "user", "content": f"请分析以下数据并提供可视化建议：\n{message}"}],
            system_prompt="""你是数据分析专家。根据用户提供的数据：
1. 给出数据分析和洞察
2. 建议适合的可视化图表类型（柱状图/雷达图/饼图/热力图等）
3. 用 ASCII 艺术给出简单的图表预览（如果适用）
4. 给出数据驱动的建议""",
            max_tokens=1536,
        )

        return {
            "success": True,
            "data": {
                "skill": "data_visualizer",
                "analysis": response.content,
                "tokens_used": response.tokens_used,
                "mode": "llm" if llm.is_available else "fallback",
            },
            "message": "数据分析完成",
        }
