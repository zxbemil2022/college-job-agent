"""
简历路由 —— Controller层（升级版：支持真实文件上传和解析）
"""
import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.core.config import settings
from app.models.user import User
from app.services.resume_service import ResumeService
from app.services.resume_parser import ResumeParser
from app.skills.basic_skills import ResumeParseSkill
from app.api.schemas import ResumeCreateRequest, ResumeUpdateRequest

router = APIRouter(prefix="/api/v1/resumes", tags=["简历"])


@router.post("", summary="创建简历")
async def create_resume(
    req: ResumeCreateRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.create_resume(user.id, req.model_dump(exclude_none=True))
    return {"code": 0, "message": "创建成功", "data": resume}


@router.get("", summary="获取简历列表")
async def list_resumes(
    skip: int = 0,
    limit: int = 20,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    return {"code": 0, "data": await service.get_user_resumes(user.id, skip, limit)}


@router.get("/{resume_id}", summary="获取简历详情")
async def get_resume(
    resume_id: int,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.get_resume(resume_id)
    return {"code": 0, "data": resume}


@router.put("/{resume_id}", summary="更新简历")
async def update_resume(
    resume_id: int,
    req: ResumeUpdateRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.update_resume(resume_id, req.model_dump(exclude_none=True))
    return {"code": 0, "message": "更新成功", "data": resume}


@router.delete("/{resume_id}", summary="删除简历")
async def delete_resume(
    resume_id: int,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    await service.delete_resume(resume_id)
    return {"code": 0, "message": "删除成功"}


@router.post("/upload", summary="上传并解析简历文件")
async def upload_resume(
    file: UploadFile = File(...),
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """上传 PDF/Word 简历文件，自动提取文本并解析"""
    # 1. 验证文件类型
    filename = file.filename or "resume.pdf"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("pdf", "docx", "doc", "txt"):
        return {"code": -1, "message": f"不支持的文件格式: {ext}，请上传 PDF/Word/TXT 文件"}

    # 2. 保存文件到磁盘
    upload_dir = os.path.join(settings.UPLOAD_DIR, str(user.id))
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, filename)

    content_bytes = await file.read()
    with open(file_path, "wb") as f:
        f.write(content_bytes)

    # 3. 提取文本
    parser = ResumeParser()
    raw_text = parser.extract_text(file_path, ext)
    if not raw_text:
        raw_text = f"[文件已保存] {filename} ({len(content_bytes)} bytes)\n\n"
        raw_text += "⚠️ PDF/DOCX 文本提取需要安装相应依赖包。\n"
        raw_text += "已保存文件供后续处理。"

    # 4. 创建简历记录
    service = ResumeService(db)
    resume = await service.create_resume(user.id, {
        "title": f"简历 - {filename}",
        "file_url": file_path,
        "file_type": ext,
        "raw_text": raw_text[:10000],  # 限制长度
    })

    # 5. 尝试AI解析（如果有LLM或使用规则引擎）
    parse_skill = ResumeParseSkill()
    parse_result = await parse_skill.execute({
        "user_id": user.id,
        "message": raw_text[:4000],
        "db_session": db,
    })

    parsed_data = {}
    if parse_result.get("success") and parse_result.get("data", {}).get("parsed"):
        parsed_data = parse_result["data"]["parsed"]
        # 更新简历结构化字段
        update_fields = {}
        if isinstance(parsed_data, dict):
            for field in ["full_name", "email", "phone", "university", "major", "degree"]:
                if parsed_data.get(field):
                    update_fields[field] = parsed_data[field]
            if parsed_data.get("skills"):
                update_fields["skills"] = parsed_data["skills"]
            if parsed_data.get("graduation_year"):
                update_fields["graduation_year"] = parsed_data["graduation_year"]
        if update_fields:
            resume = await service.update_resume(resume.id, update_fields)

    return {
        "code": 0,
        "message": "上传成功，简历已解析",
        "data": {
            "resume": resume,
            "parsed": parsed_data,
            "raw_text_preview": raw_text[:500],
        },
    }
