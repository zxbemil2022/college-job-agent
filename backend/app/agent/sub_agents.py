"""
子Agent模块：简历Agent、面试Agent、岗位Agent（接入 LLM）

多Agent协作架构中，每个子Agent根据意图调用LLM生成专业回复
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from app.core.llm import get_llm_client, SYSTEM_PROMPTS


class BaseSubAgent(ABC):
    """子Agent基类"""

    name: str = "base"
    description: str = ""

    @abstractmethod
    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def _build_response(self, content: str, message_type: str = "text", **kwargs) -> Dict[str, Any]:
        return {"content": content, "message_type": message_type, "metadata": kwargs}

    def _get_conversation_history(self, context: Dict[str, Any]) -> List[Dict[str, str]]:
        """从上下文提取对话历史"""
        history = context.get("conversation_history", [])
        return [
            {"role": h["role"], "content": h["content"]}
            for h in history[-10:]  # 最近10轮
        ]


class ResumeAgent(BaseSubAgent):
    """简历Agent —— 处理简历优化、解析、创建"""

    name = "resume_agent"
    description = "负责简历解析、优化、创建、评分"

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent = context.get("intent", "resume_optimize")
        message = context.get("message", "")
        skill_results = context.get("skill_results", {})
        history = self._get_conversation_history(context)

        # 选择对应的 system prompt
        prompt_map = {
            "resume_optimize": "resume_optimize",
            "resume_parse": "resume_parse",
            "resume_create": "resume_optimize",
        }
        system_key = prompt_map.get(intent, "resume_optimize")

        # 整合 Skill 结果
        skill_context = ""
        for skill_name, result in skill_results.items():
            data = result.get("data", {})
            for key in ["optimized_content", "parsed", "analysis"]:
                if data.get(key):
                    skill_context += f"\n[{skill_name} 结果]:\n{str(data[key])[:800]}\n"

        # 构建消息
        messages = history + [{"role": "user", "content": message}]
        if skill_context:
            messages.insert(-1, {"role": "system", "content": f"以下是Skill分析结果供参考：{skill_context}"})

        llm = get_llm_client()
        response = await llm.chat(
            messages=messages,
            system_prompt=SYSTEM_PROMPTS[system_key],
            max_tokens=2048,
        )

        return self._build_response(
            response.content,
            agent=self.name,
            mode="llm" if llm.is_available else "fallback",
            tokens_used=response.tokens_used,
        )


class InterviewAgent(BaseSubAgent):
    """面试Agent —— 处理模拟面试和面试准备"""

    name = "interview_agent"
    description = "负责模拟面试、面试题生成、面试评估"

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent = context.get("intent", "interview_question")
        message = context.get("message", "")
        skill_results = context.get("skill_results", {})
        history = self._get_conversation_history(context)

        system_key = "interview_mock" if intent == "interview_mock" else "interview_question"

        # 整合 Skill 结果（面试题生成 Skill 的结果）
        skill_context = ""
        for skill_name, result in skill_results.items():
            data = result.get("data", {})
            for key in ["questions", "content"]:
                if data.get(key):
                    skill_context += f"\n[{skill_name} 结果]:\n{str(data[key])[:800]}\n"

        messages = history + [{"role": "user", "content": message}]
        if skill_context:
            messages.insert(-1, {"role": "system", "content": f"以下是Skill分析结果供参考：{skill_context}"})

        llm = get_llm_client()
        response = await llm.chat(
            messages=messages,
            system_prompt=SYSTEM_PROMPTS[system_key],
            max_tokens=2048,
        )

        return self._build_response(
            response.content,
            agent=self.name,
            mode="llm" if llm.is_available else "fallback",
            tokens_used=response.tokens_used,
        )


class JobAgent(BaseSubAgent):
    """岗位Agent —— 处理岗位搜索、推荐、匹配、Offer对比、职业规划"""

    name = "job_agent"
    description = "负责岗位搜索、推荐、人岗匹配、Offer对比、职业规划"

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent = context.get("intent", "job_search")
        message = context.get("message", "")
        skill_results = context.get("skill_results", {})
        history = self._get_conversation_history(context)

        # 映射意图到 system prompt
        prompt_map = {
            "job_search": "general_assistant",
            "job_recommend": "general_assistant",
            "job_match": "job_match",
            "offer_compare": "offer_compare",
            "career_plan": "career_plan",
        }
        system_key = prompt_map.get(intent, "general_assistant")

        # 整合 Skill 结果
        skill_context = ""
        for skill_name, result in skill_results.items():
            data = result.get("data", {})
            for key in ["analysis", "plan", "results", "report"]:
                if data.get(key):
                    skill_context += f"\n[{skill_name} 结果]:\n{str(data[key])[:800]}\n"

        messages = history + [{"role": "user", "content": message}]
        if skill_context:
            messages.insert(-1, {"role": "system", "content": f"以下是Skill分析结果供参考：{skill_context}"})

        llm = get_llm_client()
        response = await llm.chat(
            messages=messages,
            system_prompt=SYSTEM_PROMPTS[system_key],
            max_tokens=2048,
        )

        return self._build_response(
            response.content,
            agent=self.name,
            mode="llm" if llm.is_available else "fallback",
            tokens_used=response.tokens_used,
        )
