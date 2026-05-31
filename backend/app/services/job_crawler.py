"""
岗位爬虫模块 —— 自动爬取招聘数据并入库

数据源：模拟主流招聘平台数据格式
支持：关键词搜索、分页、去重、批量入库
"""
import hashlib
import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.job import Job, JobType, JobStatus
from app.dao.job_dao import JobDAO


class JobCrawler:
    """
    岗位爬虫 —— 爬取招聘数据

    生产环境可替换为真实爬虫（requests + BeautifulSoup / Selenium）
    当前实现：模拟数据生成 + 去重入库
    """

    # ── 模拟数据模板 ──────────────────────────────

    COMPANIES = [
        {"name": "字节跳动", "industry": "互联网", "size": "10000人以上", "logo": "🏢"},
        {"name": "阿里巴巴", "industry": "互联网", "size": "10000人以上", "logo": "🏢"},
        {"name": "腾讯", "industry": "互联网", "size": "10000人以上", "logo": "🏢"},
        {"name": "美团", "industry": "互联网", "size": "10000人以上", "logo": "🏢"},
        {"name": "华为", "industry": "通信/IT", "size": "10000人以上", "logo": "🏢"},
        {"name": "小米", "industry": "智能硬件", "size": "10000人以上", "logo": "🏢"},
        {"name": "哔哩哔哩", "industry": "互联网", "size": "5000-10000人", "logo": "🎬"},
        {"name": "小红书", "industry": "互联网", "size": "1000-5000人", "logo": "📕"},
        {"name": "得物App", "industry": "电商", "size": "1000-5000人", "logo": "👟"},
        {"name": "商汤科技", "industry": "AI", "size": "1000-5000人", "logo": "🤖"},
        {"name": "大疆创新", "industry": "智能硬件", "size": "5000-10000人", "logo": "🚁"},
        {"name": "蔚来汽车", "industry": "新能源汽车", "size": "10000人以上", "logo": "🚗"},
    ]

    JOB_TEMPLATES = [
        {
            "title": "Java后端开发工程师",
            "department": "技术部",
            "description": "负责核心业务系统的后端设计与开发，参与系统架构优化。",
            "requirements": ["Java基础扎实", "熟悉Spring Boot/MyBatis", "了解MySQL/Redis", "有项目经验优先"],
            "responsibilities": ["参与需求分析和技术方案设计", "编写高质量代码", "参与Code Review", "解决线上问题"],
            "benefits": ["五险一金", "带薪年假", "弹性工作", "免费三餐", "健身房"],
            "tags": ["Java", "Spring", "后端", "应届生"],
            "experience": "应届生",
            "education": "本科及以上",
            "salary_range": (15, 25),
        },
        {
            "title": "前端开发工程师",
            "department": "技术部",
            "description": "负责Web前端页面开发，参与组件库建设和性能优化。",
            "requirements": ["HTML/CSS/JS基础扎实", "熟悉Vue或React", "了解Webpack/Vite", "有项目经验优先"],
            "responsibilities": ["开发高质量前端页面", "参与组件库建设", "前端性能优化"],
            "benefits": ["五险一金", "带薪年假", "弹性工作"],
            "tags": ["前端", "Vue", "React", "校招"],
            "experience": "应届生",
            "education": "本科及以上",
            "salary_range": (14, 24),
        },
        {
            "title": "数据分析师",
            "department": "数据部",
            "description": "负责业务数据分析，为产品和运营决策提供数据支持。",
            "requirements": ["SQL熟练", "Python/R至少一种", "了解统计学基础", "逻辑思维强"],
            "responsibilities": ["业务数据分析", "搭建数据看板", "输出分析报告"],
            "benefits": ["五险一金", "带薪年假"],
            "tags": ["数据分析", "SQL", "Python", "校招"],
            "experience": "应届生",
            "education": "本科及以上",
            "salary_range": (12, 22),
        },
        {
            "title": "产品经理",
            "department": "产品部",
            "description": "负责产品需求分析和功能设计，推动产品迭代优化。",
            "requirements": ["逻辑清晰", "沟通能力强", "有产品思维", "会用Axure/Figma"],
            "responsibilities": ["需求调研和分析", "产品原型设计", "跟进开发进度", "数据分析"],
            "benefits": ["五险一金", "带薪年假", "弹性工作"],
            "tags": ["产品", "校招", "互联网"],
            "experience": "应届生",
            "education": "本科及以上",
            "salary_range": (13, 23),
        },
        {
            "title": "算法工程师",
            "department": "AI研究院",
            "description": "负责推荐/搜索/NLP等算法研发，持续优化模型效果。",
            "requirements": ["机器学习基础扎实", "Python/TensorFlow/PyTorch", "有论文或竞赛经历优先", "硕士及以上"],
            "responsibilities": ["算法模型研发", "数据分析和特征工程", "模型部署和优化"],
            "benefits": ["五险一金", "带薪年假", "股票期权", "顶配电脑"],
            "tags": ["算法", "AI", "深度学习", "校招"],
            "experience": "应届生",
            "education": "硕士及以上",
            "salary_range": (25, 40),
        },
        {
            "title": "测试开发工程师",
            "department": "质量部",
            "description": "负责自动化测试框架开发和测试工具建设。",
            "requirements": ["编程基础好", "了解测试理论", "熟悉Linux", "细心负责"],
            "responsibilities": ["自动化测试开发", "测试工具建设", "质量流程优化"],
            "benefits": ["五险一金", "带薪年假"],
            "tags": ["测试", "自动化", "校招"],
            "experience": "应届生",
            "education": "本科及以上",
            "salary_range": (13, 22),
        },
    ]

    LOCATIONS = ["北京", "上海", "深圳", "杭州", "广州", "成都", "南京", "武汉"]

    def __init__(self, db: AsyncSession):
        self.db = db
        self.job_dao = JobDAO(db)

    async def crawl_and_save(self, keyword: str = "", count: int = 20) -> List[Job]:
        """爬取岗位并保存到数据库"""
        jobs = self._generate_jobs(keyword, count)
        saved = []
        for job_data in jobs:
            # 去重：根据 title + company 的 hash
            dedup_key = hashlib.md5(
                f"{job_data['title']}{job_data['company']}".encode()
            ).hexdigest()

            # 检查是否已存在
            existing = await self.job_dao.find_by(
                title=job_data["title"],
                company=job_data["company"],
            )
            if existing:
                # 更新已有岗位
                job_data.pop("title", None)
                job_data.pop("company", None)
                updated = await self.job_dao.update(existing.id, **job_data)
                saved.append(updated)
            else:
                created = await self.job_dao.create(**job_data)
                saved.append(created)

        return saved

    def _generate_jobs(self, keyword: str, count: int) -> List[Dict[str, Any]]:
        """生成模拟岗位数据"""
        jobs = []
        random.shuffle(self.JOB_TEMPLATES)
        random.shuffle(self.COMPANIES)

        for i in range(min(count, len(self.JOB_TEMPLATES) * len(self.COMPANIES))):
            template = self.JOB_TEMPLATES[i % len(self.JOB_TEMPLATES)]
            company = self.COMPANIES[i % len(self.COMPANIES)]
            location = random.choice(self.LOCATIONS)
            posted_days = random.randint(1, 30)

            # 根据关键词过滤
            if keyword:
                title = template["title"]
                if keyword.lower() not in title.lower() and keyword.lower() not in " ".join(template.get("tags", [])).lower():
                    continue

            job_data = {
                "title": template["title"],
                "company": company["name"],
                "company_logo": company["logo"],
                "company_size": company["size"],
                "company_industry": company["industry"],
                "job_type": random.choice(["full_time", "internship", "campus"]),
                "status": "open",
                "department": template["department"],
                "location": location,
                "salary_min": template["salary_range"][0],
                "salary_max": template["salary_range"][1],
                "salary_unit": "千/月",
                "experience_required": template["experience"],
                "education_required": template["education"],
                "headcount": random.randint(1, 5),
                "description": template["description"],
                "requirements": template["requirements"],
                "responsibilities": template["responsibilities"],
                "benefits": template["benefits"],
                "tags": template["tags"],
                "source": "simulated_crawler",
                "source_url": f"https://www.zhipin.com/job_detail/xxx{i}.html",
                "posted_date": datetime.utcnow() - timedelta(days=posted_days),
                "deadline": datetime.utcnow() + timedelta(days=30),
            }
            jobs.append(job_data)

        return jobs

    def search_offline(self, keyword: str = "", job_type: str = "", location: str = "", count: int = 20) -> List[Dict]:
        """离线搜索（不访问数据库，直接生成结果）"""
        jobs = self._generate_jobs(keyword, count * 3)

        # 过滤
        if job_type:
            jobs = [j for j in jobs if j["job_type"] == job_type]
        if location:
            jobs = [j for j in jobs if location in j["location"]]

        return jobs[:count]
