"""
Agent 调度服务 —— 多Agent协作架构核心（v3.0）

架构：主Agent (Orchestrator) → 子Agent + Skill链 + 面试状态机
特性：面试引擎内置题库、对话历史管理、爬虫数据集成
"""
import uuid
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.dao.conversation_dao import ConversationDAO
from app.agent.intent_engine import IntentEngine
from app.agent.sub_agents import ResumeAgent, InterviewAgent, JobAgent
from app.skills import create_skill_registry
from app.core.llm import get_llm_client, SYSTEM_PROMPTS
from app.services.interview_engine import InterviewEngine

# ── 面试引擎会话存储 ──────────────────────────────
_interview_sessions: Dict[str, InterviewEngine] = {}


class AgentService:
    """主 Agent（编排器）"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.conv_dao = ConversationDAO(db)
        self.intent_engine = IntentEngine()
        self.skill_registry = create_skill_registry()
        self.resume_agent = ResumeAgent()
        self.interview_agent = InterviewAgent()
        self.job_agent = JobAgent()

    async def process_message(
        self, user_id: int, message: str, session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """核心调度入口"""
        if not session_id:
            session_id = str(uuid.uuid4())

        # 1. 保存用户消息
        await self.conv_dao.create(
            user_id=user_id, session_id=session_id,
            role="user", content=message,
        )

        # 2. 加载对话历史
        history = await self._load_history(session_id)

        # 3. 意图识别
        intent = await self.intent_engine.detect(message)

        # 4. 面试模拟 —— 使用状态机引擎（不依赖LLM）
        if intent == "interview_mock":
            return await self._handle_interview_mock(user_id, session_id, message, history)

        # 5. 问候语处理
        if intent == "greeting":
            return await self._handle_greeting(user_id, session_id, message)

        agent_name = self._route_agent(intent)

        # 6. 执行Skill链
        skills_to_run = self.skill_registry.get_skills_for_intent(intent)
        skill_results = {}
        for skill_name in skills_to_run:
            skill = self.skill_registry.get_skill(skill_name)
            if skill:
                try:
                    skill_results[skill_name] = await skill.execute({
                        "user_id": user_id, "message": message,
                        "intent": intent, "db_session": self.db,
                        "conversation_history": history,
                        "skill_results": skill_results,
                    })
                except Exception as e:
                    skill_results[skill_name] = {"success": False, "message": str(e)}

        # 7. 委托子Agent
        sub_agent = self._get_agent(agent_name)
        response = await sub_agent.process({
            "user_id": user_id, "message": message,
            "intent": intent,
            "skill_results": skill_results,
            "conversation_history": history,
        })

        # 8. 保存响应
        metadata = response.get("metadata", {})
        await self.conv_dao.create(
            user_id=user_id, session_id=session_id,
            role="assistant",
            content=response.get("content", ""),
            intent=intent, agent_name=agent_name,
            skill_used=",".join(skills_to_run) if skills_to_run else None,
            message_type=response.get("message_type", "text"),
            metadata_=metadata, tokens_used=metadata.get("tokens_used"),
        )

        return {
            "session_id": session_id, "intent": intent,
            "agent": agent_name, "skills_used": skills_to_run,
            "response": response,
        }

    # ── 面试模拟处理（状态机驱动） ─────────────────

    async def _handle_interview_mock(
        self, user_id: int, session_id: str, message: str, history: List[Dict]
    ) -> Dict[str, Any]:
        """处理面试模拟 —— 状态机引擎"""
        msg_lower = message.strip().lower()

        # 检测面试类型选择或控制命令
        type_map = {
            "技术": "technical", "技术面试": "technical", "technical": "technical",
            "hr": "hr", "人事": "hr", "hr面试": "hr",
            "前端": "frontend", "前端面试": "frontend", "frontend": "frontend",
            "综合": "mixed", "综合面试": "mixed", "mixed": "mixed",
        }

        # 检查是否在已有面试会话中
        engine = _interview_sessions.get(session_id)

        # 控制命令
        if msg_lower in ("结束面试", "结束", "退出面试", "停止面试", "stop", "quit"):
            if engine:
                report = engine.get_report()
                del _interview_sessions[session_id]
                return self._save_and_return(user_id, session_id, report, "interview_mock", "interview_agent")

        if msg_lower in ("评估报告", "报告", "查看报告", "report"):
            if engine:
                report = engine.get_report()
                return self._save_and_return(user_id, session_id, report, "interview_mock", "interview_agent")
            else:
                return self._save_and_return(user_id, session_id,
                    "📋 还没有面试记录。请先选择面试类型开始模拟：\n• **技术面试**\n• **HR面试**\n• **前端面试**\n• **综合面试**",
                    "interview_mock", "interview_agent")

        # 如果已有进行中的面试
        if engine and engine.state and engine.state.status == "in_progress":
            response_text, state = engine.answer(message)
            if engine.state.status == "completed":
                # 面试结束，自动生成报告
                report = engine.get_report()
                del _interview_sessions[session_id]
                return self._save_and_return(user_id, session_id, report, "interview_mock", "interview_agent")
            return self._save_and_return(user_id, session_id, response_text, "interview_mock", "interview_agent",
                                         metadata={"interview_state": state})

        # 新面试 —— 检测类型
        interview_type = "mixed"
        for keyword, itype in type_map.items():
            if keyword in msg_lower:
                interview_type = itype
                break

        # 也可能是消息中包含了面试类型
        if "开始" in msg_lower or "模拟" in msg_lower or "面试" in msg_lower:
            # 启动面试
            engine = InterviewEngine()
            welcome, state = engine.start(interview_type, 5)
            _interview_sessions[session_id] = engine
            return self._save_and_return(user_id, session_id, welcome, "interview_mock", "interview_agent",
                                         metadata={"interview_state": state})

        # 默认：提示选择面试类型
        prompt = """🎯 **AI模拟面试**

请选择面试类型开始：
• 💻 **技术面试** —— 算法、数据结构、系统设计
• 🤝 **HR面试** —— 行为问题、职业规划
• 🎨 **前端面试** —— JS/Vue/性能优化
• 🎲 **综合面试** —— 混合题型

回复类型名称即可开始（如：`技术面试`）。

⏹️ 随时回复 `结束面试` 停止模拟。
📊 回复 `评估报告` 查看面试报告。"""

        return self._save_and_return(user_id, session_id, prompt, "interview_mock", "interview_agent")

    # ── 辅助方法 ───────────────────────────────────

    def _save_and_return(self, user_id, session_id, content, intent, agent, **kw):
        """保存消息并返回"""
        return {
            "session_id": session_id, "intent": intent,
            "agent": agent, "skills_used": ["interview_mock"] if intent == "interview_mock" else [],
            "response": {"content": content, "message_type": "text", "metadata": kw.get("metadata", {})},
        }

    async def _load_history(self, session_id: str) -> List[Dict[str, str]]:
        try:
            messages = await self.conv_dao.get_session_messages(session_id, limit=20)
            return [{"role": m.role, "content": m.content} for m in messages[-20:]]
        except Exception:
            return []

    async def _handle_greeting(self, user_id, session_id, message):
        llm = get_llm_client()
        resp = await llm.chat(
            messages=[{"role": "user", "content": message}],
            system_prompt=SYSTEM_PROMPTS["general_assistant"], max_tokens=512,
        )
        await self.conv_dao.create(
            user_id=user_id, session_id=session_id,
            role="assistant", content=resp.content,
            intent="greeting", agent_name="main_agent",
        )
        return {
            "session_id": session_id, "intent": "greeting",
            "agent": "main_agent", "skills_used": [],
            "response": {"content": resp.content, "message_type": "text",
                         "metadata": {"mode": "llm" if llm.is_available else "fallback"}},
        }

    def _route_agent(self, intent: str) -> str:
        routing = {
            "resume_optimize": "resume_agent", "resume_parse": "resume_agent",
            "resume_create": "resume_agent",
            "interview_mock": "interview_agent", "interview_question": "interview_agent",
            "job_search": "job_agent", "job_recommend": "job_agent",
            "job_match": "job_agent", "offer_compare": "job_agent",
            "career_plan": "job_agent",
        }
        return routing.get(intent, "job_agent")

    def _get_agent(self, agent_name: str):
        agents = {
            "resume_agent": self.resume_agent,
            "interview_agent": self.interview_agent,
            "job_agent": self.job_agent,
        }
        return agents.get(agent_name, self.job_agent)
