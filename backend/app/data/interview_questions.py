"""
内置面试题库 —— 不依赖LLM也能进行真实面试模拟

题目按类型和技术栈分类，包含参考答案和评分标准
"""
from typing import List, Dict, Any
import random

# ── 技术面试题库 ──────────────────────────────────

TECHNICAL_QUESTIONS: Dict[str, List[Dict[str, Any]]] = {
    # 后端开发
    "backend": [
        {
            "id": "be_001",
            "question": "请解释进程和线程的区别，以及在什么场景下选择多进程而非多线程？",
            "category": "操作系统",
            "difficulty": "medium",
            "reference_answer": "进程是资源分配的基本单位，线程是CPU调度的基本单位。主要区别：1)进程拥有独立内存空间，线程共享进程内存；2)进程切换开销大，线程切换开销小；3)进程间通信需要IPC，线程间可直接通信。选择多进程的场景：需要更高稳定性（一个进程崩溃不影响其他）、CPU密集型任务（绕过GIL）、需要充分利用多核。",
            "scoring_points": ["独立内存空间", "切换开销", "通信方式", "GIL理解", "场景分析"],
            "follow_up": "你能说说Python的GIL是什么，以及如何绕过它吗？"
        },
        {
            "id": "be_002",
            "question": "设计一个短链接系统（类似TinyURL），需要考虑哪些方面？",
            "category": "系统设计",
            "difficulty": "hard",
            "reference_answer": "核心功能：长链接→短链接映射，访问短链接→301重定向。设计要点：1)哈希算法选择(MD5截取/自增ID+Base62编码)；2)分布式ID生成（雪花算法）；3)缓存策略(Redis LRU)；4)数据库选型(MySQL+分库分表)；5)高可用(主从+哨兵)；6)限流防刷。QPS预估：写入1000/s，读取10000/s。",
            "scoring_points": ["哈希策略", "分布式ID", "缓存设计", "数据库方案", "高可用", "QPS估算"],
            "follow_up": "如果短链接被恶意遍历，你如何防护？"
        },
        {
            "id": "be_003",
            "question": "谈谈你对RESTful API设计的理解，如何设计一个好的API？",
            "category": "API设计",
            "difficulty": "easy",
            "reference_answer": "RESTful核心原则：1)资源导向(名词复数URL)；2)HTTP方法语义(GET查询/POST创建/PUT更新/DELETE删除)；3)状态码规范(200/201/400/404/500)；4)无状态(每个请求包含全部认证信息)；5)版本管理(/api/v1/)；6)分页与过滤(?page=1&limit=20)；7)HATEOAS超媒体驱动。好的设计还包括统一的错误格式、合理的嵌套深度。",
            "scoring_points": ["资源命名", "HTTP方法", "状态码", "无状态", "版本控制", "分页"],
            "follow_up": "GraphQL相比REST有什么优势和劣势？"
        },
        {
            "id": "be_004",
            "question": "MySQL索引的底层数据结构是什么？为什么用B+树而不是红黑树？",
            "category": "数据库",
            "difficulty": "medium",
            "reference_answer": "MySQL InnoDB使用B+树。原因：1)B+树非叶子节点只存键不存数据，树更矮，磁盘IO次数更少；2)叶子节点形成有序链表，范围查询效率高；3)节点大小对齐磁盘页(16KB)，减少IO。红黑树是二叉树，高度大导致IO多，不适合磁盘存储。",
            "scoring_points": ["B+树结构", "范围查询优势", "磁盘IO优化", "对比红黑树", "页对齐"],
            "follow_up": "什么情况下索引会失效？举三个例子。"
        },
        {
            "id": "be_005",
            "question": "请描述一个你遇到的最有挑战性的技术问题，以及你是如何解决的？",
            "category": "项目经验",
            "difficulty": "medium",
            "reference_answer": "遵循STAR法则：S(情境)——在XX项目中，遇到了数据库慢查询导致接口超时；T(任务)——需要将响应时间从3s降到200ms以内；A(行动)——1)使用慢查询日志定位问题SQL；2)分析执行计划发现全表扫描；3)添加联合索引；4)引入Redis缓存热点数据；5)读写分离。R(结果)——响应时间降到150ms，QPS提升3倍。",
            "scoring_points": ["STAR结构", "问题定位", "方案设计", "量化结果", "技术深度"],
            "follow_up": "如果让你重新做一次，你会有什么不同的做法？"
        },
    ],
    # 前端开发
    "frontend": [
        {
            "id": "fe_001",
            "question": "请解释浏览器的事件循环（Event Loop），宏任务和微任务的区别？",
            "category": "JavaScript",
            "difficulty": "medium",
            "reference_answer": "事件循环是JS的执行机制。JS是单线程的，通过事件循环实现异步。执行流程：同步代码→微任务队列清空→取一个宏任务执行→清空微任务→下一个宏任务...。宏任务：setTimeout、setInterval、I/O、UI渲染。微任务：Promise.then、MutationObserver、queueMicrotask。微任务优先级高于宏任务。",
            "scoring_points": ["单线程理解", "事件循环流程", "宏任务举例", "微任务举例", "优先级"],
            "follow_up": "async/await的原理是什么？和Promise有什么关系？"
        },
        {
            "id": "fe_002",
            "question": "Vue3的响应式原理和Vue2有什么不同？Proxy相比Object.defineProperty的优势？",
            "category": "Vue框架",
            "difficulty": "medium",
            "reference_answer": "Vue2用Object.defineProperty劫持属性getter/setter，缺点：1)无法检测新增/删除属性(Vue.set解决)；2)无法监听数组索引和长度变化；3)需要递归遍历所有属性。Vue3用Proxy代理整个对象：1)可以拦截13种操作；2)支持数组和Map/Set；3)惰性响应(用到才代理)；4)性能更好。",
            "scoring_points": ["defineProperty缺陷", "Proxy优势", "数组处理", "惰性响应"],
            "follow_up": "ref和reactive的区别是什么？什么场景用哪个？"
        },
        {
            "id": "fe_003",
            "question": "Web性能优化有哪些常用手段？请从网络、渲染、JS执行三个维度说明。",
            "category": "性能优化",
            "difficulty": "medium",
            "reference_answer": "网络层：1)资源压缩(Gzip/Brotli)；2)CDN加速；3)HTTP/2多路复用；4)资源预加载(prefetch/preload)；5)图片优化(WebP/懒加载)。渲染层：1)减少重排重绘；2)虚拟列表；3)CSS containment；4)骨架屏。JS层：1)代码分割(tree shaking)；2)路由懒加载；3)debounce/throttle；4)Web Worker处理计算密集任务。",
            "scoring_points": ["网络优化", "渲染优化", "JS优化", "具体技术", "量化思维"],
            "follow_up": "如何衡量一个页面的性能？你知道哪些性能指标？"
        },
    ],
    # 算法/通用
    "algorithm": [
        {
            "id": "al_001",
            "question": "请写一个函数判断链表是否有环，使用O(1)额外空间。",
            "category": "数据结构",
            "difficulty": "easy",
            "reference_answer": "快慢指针法(Floyd判圈算法)：慢指针每次走1步，快指针每次走2步。如果有环，快慢指针必然相遇。时间复杂度O(n)，空间复杂度O(1)。代码：while fast and fast.next: slow=slow.next; fast=fast.next.next; if slow==fast: return True。",
            "scoring_points": ["快慢指针思路", "复杂度分析", "边界条件", "代码实现"],
            "follow_up": "如何找到环的入口节点？"
        },
        {
            "id": "al_002",
            "question": "LRU缓存机制如何实现？要求get和put都是O(1)。",
            "category": "数据结构",
            "difficulty": "medium",
            "reference_answer": "使用哈希表+双向链表。哈希表存储key→链表节点指针，实现O(1)查找。双向链表维护访问顺序：最新访问的移到链表头，最久未使用的在链表尾。get：查哈希表，找到则移到链表头。put：存在则更新值+移到头；不存在则插入头部，如果容量超限删除尾部节点。",
            "scoring_points": ["数据结构选择", "哈希表+链表配合", "get/put逻辑", "复杂度分析"],
            "follow_up": "如果数据量很大，内存存不下怎么办？"
        },
    ],
}

# ── HR面试题库 ────────────────────────────────────

HR_QUESTIONS: List[Dict[str, Any]] = [
    {
        "id": "hr_001",
        "question": "请做一个简短的自我介绍。",
        "category": "自我介绍",
        "reference_answer": "要点：1)30秒版本：姓名+学校+专业+求职意向；2)突出1-2个核心亮点(竞赛/项目/实习)；3)与岗位的关联。示例：我叫XX，XX大学计算机专业应届生。曾在XX公司实习，负责后端开发，主导优化了XX模块，性能提升30%。对贵司的XX岗位很感兴趣，希望能有机会加入。",
        "scoring_points": ["时间控制(1分钟)", "亮点突出", "岗位关联", "表达流畅"],
    },
    {
        "id": "hr_002",
        "question": "你为什么选择我们公司？对我们有什么了解？",
        "category": "求职动机",
        "reference_answer": "考察要点：1)对公司有真实了解(业务/技术/文化)；2)结合自身规划(不是随便投的)；3)展示热情但不过度。建议面试前浏览公司官网、技术博客、新闻。回答模板：了解公司+匹配自身+表达期待。",
        "scoring_points": ["公司了解程度", "个人规划关联", "真诚度"],
    },
    {
        "id": "hr_003",
        "question": "你未来3-5年的职业规划是什么？",
        "category": "职业规划",
        "reference_answer": "要点：1)短期(1-2年)：技术深耕，成为团队核心成员；2)中期(3-5年)：技术专家或管理方向发展；3)展示学习和成长意愿。避免：说考公/考研/创业(如果面试的是企业)。",
        "scoring_points": ["规划清晰", "可行性", "与岗位匹配"],
    },
    {
        "id": "hr_004",
        "question": "你的期望薪资是多少？",
        "category": "薪资谈判",
        "reference_answer": "策略：1)提前了解行业薪资水平；2)给出一个合理范围而非具体数字；3)可以反问公司的薪资结构。示例：我了解这个岗位应届生的薪资大概在XX-XX之间，我希望在这个范围内。也想了解一下贵司的薪资构成和福利情况。",
        "scoring_points": ["提前调研", "范围而非数字", "反问技巧"],
    },
    {
        "id": "hr_005",
        "question": "你最大的优点和缺点是什么？",
        "category": "自我认知",
        "reference_answer": "优点：选1-2个与岗位相关的，用事例支撑。缺点：选1个真实但不致命的，并说明改进措施。示例缺点：我有时候过于追求细节，导致进度受影响。后来我开始使用番茄工作法设定时间限制，在效率和质量之间找到平衡。",
        "scoring_points": ["优点与岗位相关", "缺点真实但可控", "有改进方案"],
    },
    {
        "id": "hr_006",
        "question": "你还有什么问题想问我们的？",
        "category": "反问环节",
        "reference_answer": "建议问3个左右有深度的问题：1)关于技术栈和架构；2)关于团队和成长(新人培训/mentor制度)；3)关于业务和产品。避免：问加班多吗/薪资还能谈吗/什么时候出结果(显得功利)。",
        "scoring_points": ["问题有深度", "体现思考", "数量适中"],
    },
]

# ── 面试评估模板 ──────────────────────────────────

INTERVIEW_FEEDBACK_TEMPLATE = """
📊 **面试评估报告**

**面试类型**：{interview_type}
**题目数量**：{question_count} 题
**回答质量**：{answered_count}/{question_count} 题

**各维度评分**：
| 维度 | 评分 | 评价 |
|------|------|------|
| 技术基础 | {tech_score}/10 | {tech_comment} |
| 表达能力 | {express_score}/10 | {express_comment} |
| 逻辑思维 | {logic_score}/10 | {logic_comment} |
| 项目经验 | {project_score}/10 | {project_comment} |

**综合评分**：{total_score}/10

**亮点**：
{strengths}

**改进建议**：
{weaknesses}

**下一步建议**：
{tips}
"""


def get_questions_by_type(interview_type: str, count: int = 5) -> List[Dict]:
    """根据面试类型获取题目"""
    questions = []

    if interview_type == "technical":
        # 从后端和算法题库中选取
        all_tech = TECHNICAL_QUESTIONS.get("backend", []) + TECHNICAL_QUESTIONS.get("algorithm", [])
        questions = random.sample(all_tech, min(count, len(all_tech)))
    elif interview_type == "hr":
        questions = random.sample(HR_QUESTIONS, min(count, len(HR_QUESTIONS)))
    elif interview_type == "frontend":
        questions = random.sample(TECHNICAL_QUESTIONS.get("frontend", []), min(count, len(TECHNICAL_QUESTIONS.get("frontend", []))))
    else:
        # 混合
        all_q = []
        for q_list in TECHNICAL_QUESTIONS.values():
            all_q.extend(q_list)
        all_q.extend(HR_QUESTIONS[:3])
        questions = random.sample(all_q, min(count, len(all_q)))

    return questions


def evaluate_answer(question: Dict, answer: str) -> Dict[str, Any]:
    """评估单个回答（基于规则）"""
    if not answer or len(answer) < 10:
        return {"score": 2, "comment": "回答过于简短，建议展开说明", "level": "weak"}

    scoring_points = question.get("scoring_points", [])
    hit_count = sum(1 for point in scoring_points if any(
        keyword in answer.lower() for keyword in point.lower().split()
    ))

    if len(answer) > 200:
        hit_count += 1
    if len(answer) > 500:
        hit_count += 1

    total = len(scoring_points) + 2
    score = min(10, int(hit_count / total * 10) + 3)

    if score >= 8:
        comment = "回答全面，要点覆盖良好"
        level = "strong"
    elif score >= 5:
        comment = "回答覆盖了部分要点，可以更深入"
        level = "medium"
    else:
        comment = "建议结合参考答案补充相关要点"
        level = "weak"

    return {"score": score, "comment": comment, "level": level}
