"""
Agent对话路由 —— Controller层（核心入口）
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.services.agent_service import AgentService
from app.api.schemas import AgentChatRequest

router = APIRouter(prefix="/api/v1/agent", tags=["AI助手"])


@router.post("/chat", summary="Agent对话")
async def agent_chat(
    req: AgentChatRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    核心AI对话接口 —— 多Agent协作 + Skill热插拔

    流程：
    1. 三层意图识别（规则→向量→LLM）
    2. 路由到专业子Agent（简历/面试/岗位）
    3. 调度相关Skill链
    4. 返回结构化响应
    """
    service = AgentService(db)
    result = await service.process_message(user.id, req.message, req.session_id)
    return {"code": 0, "data": result}


@router.post("/chat/stream", summary="Agent流式对话")
async def agent_chat_stream(
    req: AgentChatRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """流式SSE对话接口（生产环境使用）"""
    from fastapi.responses import StreamingResponse
    import asyncio
    import json

    async def event_stream():
        service = AgentService(db)
        result = await service.process_message(user.id, req.message, req.session_id)
        # 模拟流式输出
        content = result["response"].get("content", "")
        for i, char in enumerate(content):
            yield f"data: {json.dumps({'chunk': char, 'index': i})}\n\n"
            await asyncio.sleep(0.01)
        yield f"data: {json.dumps({'done': True, 'metadata': {k: v for k, v in result.items() if k != 'response'}})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
