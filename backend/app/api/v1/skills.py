"""
Skill管理路由 —— 查看/管理已注册的Skill
"""
from fastapi import APIRouter, Depends
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.skills import create_skill_registry, SkillCategory

router = APIRouter(prefix="/api/v1/skills", tags=["Skill管理"])


@router.get("", summary="获取所有已注册Skill")
async def list_skills(
    category: str = None,
    user: User = Depends(get_current_active_user),
):
    """列出所有热插拔Skill，可按分类筛选"""
    registry = create_skill_registry()

    if category:
        try:
            cat = SkillCategory(category)
            skills = registry.get_skills_by_category(cat)
        except ValueError:
            return {"code": -1, "message": f"无效分类: {category}", "valid_categories": [c.value for c in SkillCategory]}
    else:
        skills = registry.get_active_skills()

    skill_list = []
    for s in skills:
        m = s.meta
        skill_list.append({
            "name": m.name,
            "display_name": m.display_name,
            "description": m.description,
            "version": m.version,
            "category": m.category.value,
            "status": m.status.value,
            "tags": m.tags,
        })

    return {
        "code": 0,
        "data": {
            "total": len(skill_list),
            "categories": {
                "basic": len([s for s in skill_list if s["category"] == "basic"]),
                "college": len([s for s in skill_list if s["category"] == "college"]),
                "utility": len([s for s in skill_list if s["category"] == "utility"]),
            },
            "skills": skill_list,
        },
    }


@router.get("/categories", summary="获取Skill分类")
async def get_categories(user: User = Depends(get_current_active_user)):
    return {
        "code": 0,
        "data": {
            "categories": [
                {"key": "basic", "name": "基础Skill（复用原有）", "count": 5},
                {"key": "college", "name": "大学生专属Skill", "count": 4},
                {"key": "utility", "name": "通用工具Skill", "count": 4},
            ],
            "total": 13,
        },
    }
