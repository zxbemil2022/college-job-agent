"""
Pydantic Schema —— API请求/响应模型
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime


# ── 认证 ──────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=6, max_length=128)

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str

# ── 用户 ──────────────────────────────────────────

class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    university: Optional[str] = None
    major: Optional[str] = None
    graduation_year: Optional[int] = None
    avatar_url: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    university: Optional[str]
    major: Optional[str]
    graduation_year: Optional[int]
    role: str
    avatar_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# ── 简历 ──────────────────────────────────────────

class ResumeCreateRequest(BaseModel):
    title: str = Field(..., max_length=100)
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    university: Optional[str] = None
    major: Optional[str] = None
    degree: Optional[str] = None
    skills: Optional[List[str]] = None

class ResumeUpdateRequest(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    university: Optional[str] = None
    major: Optional[str] = None
    degree: Optional[str] = None
    skills: Optional[List[str]] = None
    internships: Optional[List[Any]] = None
    projects: Optional[List[Any]] = None
    raw_text: Optional[str] = None

# ── 岗位 ──────────────────────────────────────────

class JobSearchRequest(BaseModel):
    keyword: Optional[str] = None
    job_type: Optional[str] = None
    location: Optional[str] = None
    skip: int = 0
    limit: int = 20

# ── 投递 ──────────────────────────────────────────

class ApplicationSubmitRequest(BaseModel):
    job_id: int
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = None

class ApplicationUpdateRequest(BaseModel):
    status: str
    notes: Optional[str] = None

# ── Agent对话 ─────────────────────────────────────

class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: Optional[str] = None

class AgentChatResponse(BaseModel):
    session_id: str
    intent: str
    agent: str
    skills_used: List[str]
    response: dict

# ── 通用分页 ──────────────────────────────────────

class PaginationResponse(BaseModel):
    items: List[Any]
    total: int
    skip: int
    limit: int
