from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.base import get_db
from app.auth.rbac import role_required
from app.db.models import User, UserRole, Role

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/list")
async def list_users(
    current_user: dict = Depends(role_required("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User))
    users = result.scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "department": u.department,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]


@router.get("/panel-members")
async def list_panel_members(
    current_user: dict = Depends(role_required("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User)
        .join(UserRole, UserRole.user_id == User.id)
        .join(Role, Role.id == UserRole.role_id)
        .where(Role.name == "panel", User.is_active == True)
    )
    members = result.scalars().all()
    return [
        {"id": u.id, "full_name": u.full_name, "email": u.email, "ms_email": u.ms_email}
        for u in members
    ]
