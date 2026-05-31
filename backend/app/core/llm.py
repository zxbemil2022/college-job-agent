"""
LLM 客户端 —— 统一封装 OpenAI API 调用

提供：
- 同步/异步 Chat Completion
- Prompt 模板管理
- Token 估算
- 自动重试
- 降级策略（无 API Key 时使用规则引擎）
"""
import os
import time
import json
from typing import Optional, List, Dict, Any, AsyncGenerator
from dataclasses import dataclass, field
from openai import AsyncOpenAI, OpenAIError
from app.core.config import settings


@dataclass
class ChatMessage:
    role: str  # system / user / assistant
    content: str

@dataclass
class LLMResponse:
    content: str
    model: str
    tokens_used: int = 0
    finish_reason: str = "stop"

# ── Prompt 模板库 ──────────────────────────────────

SYSTEM_PROMPTS = {
    # 简历相关
    "resume_optimize": """你是一位资深HR和简历优化专家，拥有10年+招聘经验。你的任务：
1. 分析用户提供的简历内容，给出具体的优化建议
2. 使用STAR法则（情境-任务-行动-结果）改写经历描述
3. 突出量化成果和核心竞争力
4. 根据目标行业调整关键词

回复格式：
- 先简要评估简历亮点和不足
- 然后逐条给出优化建议
- 最后给出改写示例""",

    "resume_parse": """你是一位简历信息提取专家。从用户提供的文本中提取结构化信息，以JSON格式返回：
{
  "full_name": "",
  "email": "",
  "phone": "",
  "university": "",
  "major": "",
  "degree": "",
  "graduation_year": 0,
  "skills": [],
  "education": [],
  "internships": [],
  "projects": [],
  "summary": ""
}
只返回JSON，不要其他说明。""",

    # 面试相关
    "interview_mock": """你是一位专业的面试官，正在对候选人进行面试。
- 根据岗位类型调整面试风格（技术面/HR面/案例面）
- 每次只问一个问题，等候选人回答后再追问
- 根据回答质量给出即时反馈
- 面试结束时给出综合评分和改进建议
- 语气专业但友好""",

    "interview_question": """你是一位面试培训专家。根据用户的目标岗位，生成：
1. 5-8个高频面试题目
2. 每题附参考答案要点
3. 面试官考察重点分析
4. 答题技巧和常见误区

按题型分类（技术基础/算法/系统设计/行为问题），标注难度。""",

    # 岗位相关
    "job_match": """你是一位人岗匹配分析师。对比候选人的简历和目标岗位的要求，从以下维度给出匹配度评分（0-100）和分析：
1. 技能匹配度
2. 学历匹配度  
3. 经验匹配度
4. 综合素质
最后给出综合评分、差距分析和提升建议。""",

    "offer_compare": """你是一位职业规划顾问。对比多个Offer，从以下维度分析：
1. 薪资待遇（现金+期权+福利）
2. 公司前景（行业地位+融资+增长）
3. 成长空间（培训+晋升+mentor）
4. 工作生活平衡（城市+通勤+加班）
5. 团队文化
给出综合推荐和决策建议。""",

    "career_plan": """你是一位大学生职业规划导师。根据学生的专业、年级、兴趣，给出：
1. 自我认知分析
2. 短期求职行动计划（3-6个月）
3. 中期发展路径（1-3年）
4. 技能提升建议
5. 学习资源推荐
回复要具体、可执行，分阶段给出时间线。""",

    # 通用对话
    "general_assistant": """你是CollegeJobAgent，一位专注于大学生求职就业的AI助手。
你的能力范围：
- 简历优化、简历解析、简历创建
- 模拟面试、面试题目生成
- 岗位搜索推荐、人岗匹配
- Offer对比、求职规划

回答要求：
- 专业但亲切，像是一位有经验的学长/学姐
- 给出具体可操作的建议
- 鼓励和引导学生
- 必要时询问更多信息以便给出更精准的建议""",
}


class LLMClient:
    """LLM 客户端 —— 统一封装"""

    def __init__(self):
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = settings.OPENAI_BASE_URL

    @property
    def is_available(self) -> bool:
        """检查 LLM 是否可用"""
        return bool(self.api_key)

    async def chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        """发送 Chat Completion 请求"""
        if not self.is_available:
            return self._fallback_response(messages, system_prompt)

        # 构建消息列表
        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)

        client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)

        for attempt in range(3):
            try:
                response = await client.chat.completions.create(
                    model=self.model,
                    messages=full_messages,
                    temperature=temperature or self.temperature,
                    max_tokens=max_tokens,
                )
                choice = response.choices[0]
                return LLMResponse(
                    content=choice.message.content or "",
                    model=response.model,
                    tokens_used=response.usage.total_tokens if response.usage else 0,
                    finish_reason=choice.finish_reason or "stop",
                )
            except OpenAIError as e:
                if attempt == 2:
                    return self._fallback_response(messages, system_prompt, str(e))
                time.sleep(1 * (attempt + 1))

        return self._fallback_response(messages, system_prompt)

    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: int = 2048,
    ) -> AsyncGenerator[str, None]:
        """流式 Chat Completion"""
        if not self.is_available:
            fallback = self._fallback_response(messages, system_prompt)
            yield fallback.content
            return

        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)

        client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)

        try:
            stream = await client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception:
            fallback = self._fallback_response(messages, system_prompt)
            yield fallback.content

    def _fallback_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        error: str = "",
    ) -> LLMResponse:
        """降级响应 —— 当 LLM 不可用时使用规则引擎"""
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m["content"]
                break

        content = self._rule_based_reply(last_user_msg, system_prompt or "")
        return LLMResponse(
            content=content,
            model="fallback/rule-engine",
            tokens_used=0,
        )

    def _rule_based_reply(self, message: str, system_prompt: str) -> str:
        """基于规则的降级回复"""
        msg_lower = message.lower()

        if "简历" in msg_lower and ("优化" in msg_lower or "改" in msg_lower):
            return """📝 **简历优化建议**（规则引擎模式）

1. **使用STAR法则**：将「负责XX工作」改为「通过XX方法，完成XX任务，实现XX%的提升」
2. **量化成果**：尽量用数字说话，如「用户增长30%」「性能提升2倍」
3. **关键词匹配**：对照目标岗位JD，嵌入相关技术关键词
4. **一页原则**：应届生简历控制在1页A4纸内
5. **格式统一**：字体、字号、间距保持一致

💡 提示：配置 OpenAI API Key 后可获得更精准的 AI 优化建议。"""

        if "面试" in msg_lower:
            return """🎯 **面试准备要点**（规则引擎模式）

1. **自我介绍**：30秒版本 + 2分钟版本都要准备
2. **项目经历**：用STAR法则准备2-3个核心项目
3. **技术基础**：复习核心课程（数据结构、算法、网络、数据库）
4. **反问环节**：准备3-5个有深度的问题问面试官
5. **模拟练习**：找同学或对着镜子练习

💡 提示：配置 OpenAI API Key 后可进行真实AI模拟面试。"""

        if "岗位" in msg_lower or "工作" in msg_lower or "求职" in msg_lower:
            return """🔍 **求职建议**（规则引擎模式）

1. **明确方向**：结合专业和兴趣确定目标岗位
2. **简历准备**：针对不同岗位准备不同版本的简历
3. **渠道拓展**：校招官网 > 招聘APP > 内推 > 社招平台
4. **时间规划**：秋招(7-10月) > 春招(2-4月) > 实习(全年)
5. **持续学习**：保持技术更新，积累项目经验

💡 提示：配置 OpenAI API Key 后可获得个性化求职规划。"""

        if "offer" in msg_lower and ("对比" in msg_lower or "比较" in msg_lower or "选" in msg_lower):
            return """⚖️ **Offer对比框架**（规则引擎模式）

建议从以下5个维度评分（每项20分，满分100）：

| 维度 | 权重 | 评估要点 |
|------|------|----------|
| 薪资待遇 | 25% | base+年终+股票+福利 |
| 成长空间 | 25% | 技术栈+培训+晋升 |
| 公司前景 | 20% | 行业+融资+趋势 |
| 工作生活 | 15% | 城市+通勤+加班 |
| 团队文化 | 15% | 氛围+mentor+价值观 |

💡 提示：配置 OpenAI API Key 后可获得详细对比分析。"""

        # 默认回复
        return f"""👋 你好！我是 CollegeJobAgent 大学生求职助手。

我可以帮你：
- ✏️ **简历优化** - 上传或粘贴简历内容
- 🎯 **模拟面试** - 各种类型的AI面试练习
- 🔍 **岗位搜索** - 搜索校招/实习岗位
- ⚖️ **Offer对比** - 多维度分析Offer
- 🗺️ **求职规划** - 个性化职业发展路径

当前运行在**规则引擎模式**（未配置 LLM API Key）。
配置 `OPENAI_API_KEY` 环境变量后即可启用 AI 智能模式。"""


# ── 全局单例 ──────────────────────────────────────

_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """获取 LLM 客户端单例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
