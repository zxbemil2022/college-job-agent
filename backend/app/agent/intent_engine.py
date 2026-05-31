"""
三层意图识别引擎

第一层：规则匹配（关键词+正则）→ 快速命中常见意图
第二层：向量相似度 → ChromaDB语义检索
第三层：LLM推理 → 兜底判断复杂意图
"""
import re
from typing import Dict, List, Optional
from app.core.config import settings


class IntentEngine:
    """
    意图识别引擎，三层递进：
    L1 规则 → L2 向量 → L3 LLM
    """

    # L1: 规则库 — 关键词 → 意图映射
    RULE_PATTERNS: Dict[str, List[str]] = {
        "resume_optimize": [
            r"优化简历", r"简历优化", r"修改简历", r"完善简历", r"简历怎么写",
            r"帮我改.*简历", r"简历建议", r"简历评分", r"简历打分",
        ],
        "resume_parse": [
            r"解析简历", r"上传简历", r"导入简历", r"简历解析", r"提取简历",
        ],
        "resume_create": [
            r"创建简历", r"新建简历", r"写一份简历", r"生成简历", r"帮我写简历",
        ],
        "interview_mock": [
            r"模拟面试", r"面试模拟", r"面试练习", r"模拟.*面", r"AI面试",
            r"面试训练", r"来一场面试", r"开始面试",
        ],
        "interview_question": [
            r"面试题", r"面试问题", r"面经", r"面试经验", r"面试准备",
            r"面试.*技巧", r"HR.*会问", r"技术面.*题目",
        ],
        "job_search": [
            r"找(工作|岗位|职位)", r"搜索.*岗位", r"有哪些.*岗位", r"招聘",
            r"内推", r"校招", r"春招", r"秋招", r"实习.*岗位",
        ],
        "job_recommend": [
            r"推荐.*岗位", r"推荐.*工作", r"适合.*岗位", r"匹配.*岗位",
            r"给我推荐", r"岗位推荐",
        ],
        "job_match": [
            r"人岗匹配", r"岗位匹配", r"匹配度", r"是否匹配", r"适合.*我吗",
        ],
        "offer_compare": [
            r"[Oo]ffer.*对比", r"[Oo]ffer.*比较", r"选哪个.*[Oo]ffer",
            r"帮我选", r"对比.*机会", r"如何选择",
        ],
        "career_plan": [
            r"职业规划", r"求职规划", r"发展方向", r"职业发展", r"学习路径",
            r"技能.*提升", r"转行", r"职业.*建议",
        ],
        "greeting": [
            r"^(你好|嗨|hello|hi|早上好|晚上好|下午好)[\s!！。.]*$",
            r"^(在吗|在不在|你好呀)[\s!！。.]*$",
        ],
    }

    def __init__(self):
        self._compile_patterns()

    def _compile_patterns(self):
        """预编译所有正则"""
        self._compiled: Dict[str, List[re.Pattern]] = {}
        for intent, patterns in self.RULE_PATTERNS.items():
            self._compiled[intent] = [re.compile(p, re.IGNORECASE) for p in patterns]

    async def detect(self, message: str) -> str:
        """主入口：三层递进识别意图"""
        # L1: 规则匹配
        intent = self._rule_match(message)
        if intent and intent != "unknown":
            return intent

        # L2: 向量检索（此处为简化实现，实际应使用ChromaDB）
        intent = await self._vector_match(message)
        if intent and intent != "unknown":
            return intent

        # L3: LLM推理（简化实现）
        intent = await self._llm_infer(message)
        return intent or "job_search"  # 默认搜索意图

    def _rule_match(self, message: str) -> Optional[str]:
        """L1 - 规则匹配"""
        for intent, patterns in self._compiled.items():
            for pattern in patterns:
                if pattern.search(message):
                    return intent
        return None

    async def _vector_match(self, message: str) -> Optional[str]:
        """L2 - 向量相似度匹配（简化实现）"""
        # 实际项目中使用 ChromaDB / sentence-transformers
        # 这里使用增强的关键词权重匹配作为替代
        weight_map = {
            "简历": {"resume_optimize": 3, "resume_parse": 2, "resume_create": 2},
            "面试": {"interview_mock": 3, "interview_question": 2},
            "岗位": {"job_search": 2, "job_recommend": 2},
            "工作": {"job_search": 2},
            "Offer": {"offer_compare": 3},
            "offer": {"offer_compare": 3},
            "职业": {"career_plan": 2},
            "求职": {"job_search": 1, "career_plan": 1},
            "实习": {"job_search": 2},
        }
        scores: Dict[str, float] = {}
        for keyword, intent_weights in weight_map.items():
            if keyword.lower() in message.lower():
                for intent, weight in intent_weights.items():
                    scores[intent] = scores.get(intent, 0) + weight

        if scores:
            best = max(scores, key=scores.get)
            if scores[best] >= 3:
                return best
        return None

    async def _llm_infer(self, message: str) -> Optional[str]:
        """L3 - LLM推理（生产环境接入OpenAI API）"""
        # 简化实现：根据消息长度和关键词做兜底判断
        msg_lower = message.lower()
        if any(w in msg_lower for w in ["面试", "面", "interview"]):
            return "interview_question"
        if any(w in msg_lower for w in ["简历", "resume", "cv"]):
            return "resume_optimize"
        return "job_search"  # 默认兜底
