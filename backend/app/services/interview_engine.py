"""
面试引擎 —— 状态机驱动的完整面试模拟

支持：开始→提问→评估→追问→结束→报告
不依赖LLM也能完整运行
"""
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from app.data.interview_questions import (
    get_questions_by_type, evaluate_answer, INTERVIEW_FEEDBACK_TEMPLATE
)


@dataclass
class InterviewState:
    """面试状态"""
    interview_type: str = "technical"       # technical / hr / frontend / mixed
    status: str = "idle"                    # idle / in_progress / completed
    questions: List[Dict] = field(default_factory=list)
    current_index: int = 0
    answers: List[Dict] = field(default_factory=list)
    question_count: int = 5

    @property
    def current_question(self) -> Optional[Dict]:
        if self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None

    @property
    def is_completed(self) -> bool:
        return self.current_index >= len(self.questions)

    @property
    def progress(self) -> Tuple[int, int]:
        return (self.current_index, len(self.questions))


class InterviewEngine:
    """
    面试引擎 —— 管理面试全生命周期

    使用方式：
    engine = InterviewEngine()
    # 开始面试
    msg, state = engine.start("technical", 5)
    # 回答问题
    msg, state = engine.answer("我的回答...")
    # ...重复...
    # 获取报告
    report = engine.get_report()
    """

    def __init__(self):
        self.state: Optional[InterviewState] = None

    def start(self, interview_type: str = "technical", question_count: int = 5) -> Tuple[str, Dict]:
        """开始面试，返回欢迎消息和第一道题"""
        self.state = InterviewState(
            interview_type=interview_type,
            status="in_progress",
            question_count=question_count,
        )
        # 加载题目
        self.state.questions = get_questions_by_type(interview_type, question_count)

        type_names = {
            "technical": "技术面试",
            "hr": "HR面试",
            "frontend": "前端面试",
            "mixed": "综合面试",
        }
        type_name = type_names.get(interview_type, "综合面试")

        welcome = f"""🎯 **{type_name}模拟开始**

面试官已就位，共 {question_count} 道题目。
请认真作答，每题回答完毕后我会给出评估并进入下一题。

准备好了吗？请看第一题：

---

**第 1/{question_count} 题**（{self.state.questions[0].get('category', '综合')} · {self.state.questions[0].get('difficulty', 'medium')}）

{self.state.questions[0]['question']}

---

💡 请直接输入你的回答。"""

        return welcome, self._state_dict()

    def answer(self, user_answer: str) -> Tuple[str, Dict]:
        """处理回答，返回评估和下一题"""
        if not self.state or self.state.status != "in_progress":
            return "面试还未开始，请先选择面试类型开始模拟。", {}

        if not user_answer or len(user_answer.strip()) < 3:
            return "回答太短了，请详细说明你的思路。面试中需要展示你的思考过程。", self._state_dict()

        # 评估当前回答
        question = self.state.current_question
        evaluation = evaluate_answer(question, user_answer)

        # 记录回答
        self.state.answers.append({
            "question": question["question"],
            "answer": user_answer,
            "evaluation": evaluation,
        })

        # 移动到下一题
        self.state.current_index += 1

        # 判断是否结束
        if self.state.is_completed:
            self.state.status = "completed"
            return self._build_final_message(evaluation), self._state_dict()

        # 下一题
        next_q = self.state.current_question
        idx = self.state.current_index + 1
        total = self.state.question_count

        # 如果题库有追问，偶尔使用
        follow_up = question.get("follow_up", "")
        if evaluation["level"] == "weak" and follow_up and self.state.current_index < total - 1:
            # 插入追问
            self.state.questions.insert(self.state.current_index, {
                "id": f"followup_{question['id']}",
                "question": f"🔍 追问：{follow_up}",
                "category": "追问",
                "difficulty": "medium",
                "scoring_points": ["逻辑清晰", "深入理解"],
            })
            self.state.question_count = len(self.state.questions)
            total = self.state.question_count
            next_q = self.state.current_question

        eval_emoji = "⭐" if evaluation["level"] == "strong" else "👍" if evaluation["level"] == "medium" else "💪"
        response = f"""{eval_emoji} **评估**：{evaluation['comment']}（{evaluation['score']}/10）

---

**第 {idx}/{total} 题**（{next_q.get('category', '综合')} · {next_q.get('difficulty', 'medium')}）

{next_q['question']}

---

💡 请继续作答。"""

        return response, self._state_dict()

    def get_report(self) -> str:
        """生成面试综合评估报告"""
        if not self.state or not self.state.answers:
            return "暂无面试数据。"

        # 计算各维度分数
        tech_scores = []
        express_scores = []
        for ans in self.state.answers:
            score = ans["evaluation"]["score"]
            tech_scores.append(score)
            # 表达能力根据回答长度估算
            answer_len = len(ans["answer"])
            if answer_len > 300:
                express_scores.append(min(10, score + 1))
            elif answer_len > 100:
                express_scores.append(score)
            else:
                express_scores.append(max(3, score - 2))

        avg_tech = sum(tech_scores) / len(tech_scores) if tech_scores else 5
        avg_express = sum(express_scores) / len(express_scores) if express_scores else 5

        # 识别亮点和弱点
        strong_answers = [a for a in self.state.answers if a["evaluation"]["level"] == "strong"]
        weak_answers = [a for a in self.state.answers if a["evaluation"]["level"] == "weak"]

        strengths = "\n".join([f"• 第{i+1}题回答较好" for i, a in enumerate(self.state.answers) if a["evaluation"]["level"] == "strong"]) or "• 无特别突出的表现"
        weaknesses = "\n".join([f"• 第{i+1}题需要加强：{a['question'][:30]}..." for i, a in enumerate(self.state.answers) if a["evaluation"]["level"] == "weak"]) or "• 整体表现均衡"

        # 逐题反馈
        detail_feedback = ""
        for i, ans in enumerate(self.state.answers):
            ev = ans["evaluation"]
            detail_feedback += f"\n**第{i+1}题**（{ev['score']}/10）\nQ: {ans['question'][:60]}...\n评价: {ev['comment']}\n"

        type_names = {"technical": "技术面试", "hr": "HR面试", "frontend": "前端面试", "mixed": "综合面试"}
        type_name = type_names.get(self.state.interview_type, "综合面试")

        report = f"""📊 **{type_name}评估报告**

**总体统计**
• 完成题目：{len(self.state.answers)}/{self.state.question_count} 题
• 平均技术分：{avg_tech:.1f}/10
• 平均表达分：{avg_express:.1f}/10
• 综合评分：{(avg_tech * 0.6 + avg_express * 0.4):.1f}/10

---

**逐题分析**
{detail_feedback}

---

**亮点**
{strengths}

**改进建议**
{weaknesses}

**下一步建议**
• 针对弱项知识点进行专项复习
• 多进行模拟面试练习，提升表达流畅度
• 准备2-3个完整项目经历，用STAR法则组织
• 建议进行更多面试模拟来提升临场应变能力"""

        return report

    def _build_final_message(self, last_evaluation: Dict) -> str:
        """构建最终消息"""
        total = len(self.state.answers)
        avg_score = sum(a["evaluation"]["score"] for a in self.state.answers) / total

        return f"""🎉 **面试结束！**

{last_evaluation['comment']}

---

📊 **初步统计**
• 完成 {total} 道题目
• 平均得分：{avg_score:.1f}/10

---

正在生成完整评估报告..."""

    def _state_dict(self) -> Dict:
        if not self.state:
            return {"status": "idle"}
        return {
            "status": self.state.status,
            "interview_type": self.state.interview_type,
            "current_index": self.state.current_index,
            "question_count": self.state.question_count,
            "progress": self.state.progress,
        }
