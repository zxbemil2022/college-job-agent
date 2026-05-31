"""
API v1 路由汇总
"""
from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.user import router as user_router
from app.api.v1.resume import router as resume_router
from app.api.v1.job import router as job_router
from app.api.v1.application import router as application_router
from app.api.v1.agent import router as agent_router
from app.api.v1.skills import router as skills_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(resume_router)
api_router.include_router(job_router)
api_router.include_router(application_router)
api_router.include_router(agent_router)
api_router.include_router(skills_router)
