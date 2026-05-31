"""
CollegeJobAgent —— 大学生求职就业智能助手

FastAPI 主入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.database import init_db
from app.core.exceptions import AppException
from app.core.middleware import limiter
from app.api import api_router
from slowapi.errors import RateLimitExceeded


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    # 启动时：初始化数据库
    await init_db()
    yield
    # 关闭时：清理资源


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 大学生求职就业智能助手

**四层技术架构：**
- 终端接入层 → Agent交互层 → Skill扩展层 → 数据服务层

**核心能力：**
- 🎯 多Agent协作（主Agent + 简历/面试/岗位子Agent）
- 🔌 Skill热插拔（13个可插拔Skill）
- 🤖 三层意图识别（规则 + 向量 + LLM）
- 📊 6张核心数据表 + 20+ RESTful API
""",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 限流 ──────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda req, exc: JSONResponse(
    status_code=429,
    content={"code": 429, "message": "请求过于频繁，请稍后再试"},
))


# ── 全局异常处理 ──────────────────────────────────
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.code,
        content={"code": exc.code, "message": exc.message},
    )


# ── 注册路由 ──────────────────────────────────────
app.include_router(api_router)


# ── 健康检查 ──────────────────────────────────────
@app.get("/health", tags=["系统"])
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/", tags=["系统"], summary="根路径")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "api_prefix": settings.API_V1_PREFIX,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
