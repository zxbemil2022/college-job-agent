// ── 通用响应 ──────────────────────
export interface ApiResponse<T = any> {
  code: number
  message?: string
  data: T
}

export interface PaginatedData<T> {
  items: T[]
  total: number
  skip: number
  limit: number
}

// ── 用户 ──────────────────────────
export interface User {
  id: number
  username: string
  email: string
  full_name?: string
  university?: string
  major?: string
  graduation_year?: number
  role: string
  avatar_url?: string
  created_at: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user_id: number
  username: string
}

// ── 简历 ──────────────────────────
export interface Resume {
  id: number
  user_id: number
  title: string
  status: string
  full_name?: string
  email?: string
  phone?: string
  university?: string
  major?: string
  skills?: string[]
  ai_score?: number
  file_url?: string
  created_at: string
}

// ── 岗位 ──────────────────────────
export interface Job {
  id: number
  title: string
  company: string
  company_logo?: string
  company_size?: string
  company_industry?: string
  job_type: string
  location?: string
  salary_min?: number
  salary_max?: number
  description?: string
  requirements?: string[]
  tags?: string[]
  posted_date?: string
}

// ── 投递 ──────────────────────────
export interface Application {
  id: number
  user_id: number
  resume_id?: number
  job_id?: number
  status: string
  match_score?: number
  submitted_at?: string
  job?: Job
  resume?: Resume
}

// ── Agent对话 ─────────────────────
export interface AgentChatRequest {
  message: string
  session_id?: string
}

export interface AgentChatResponse {
  session_id: string
  intent: string
  agent: string
  skills_used: string[]
  response: {
    content: string
    message_type: string
    metadata?: Record<string, any>
  }
}

// ── Skill ─────────────────────────
export interface SkillMeta {
  name: string
  display_name: string
  description: string
  version: string
  category: 'basic' | 'college' | 'utility'
  status: string
  tags: string[]
}
