from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from groq import AsyncGroq

from app.db.base import get_db
from app.auth.rbac import role_required, require_any
from app.services.interview_service import InterviewService
from app.models.schemas import FeedbackSubmit, PanelAssignRequest, InterviewCreate
from app.utils.openai_client import get_openai_client

router = APIRouter(prefix="/interviews", tags=["interviews"])


@router.post("/create")
async def create_interview(
    payload: InterviewCreate,
    current_user: dict = Depends(role_required("admin")),
    db: AsyncSession = Depends(get_db),
    openai_client: AsyncGroq = Depends(get_openai_client),
):
    service = InterviewService(db, openai_client)
    return await service.create_interview(
        candidate_id=payload.candidate_id,
        jd_id=payload.jd_id,
        panel_user_id=payload.panel_user_id,
        stage=payload.stage,
        created_by=current_user["sub"],
    )


@router.post("/assign-panel")
async def assign_panel(
    payload: PanelAssignRequest,
    current_user: dict = Depends(role_required("admin")),
    db: AsyncSession = Depends(get_db),
    openai_client: AsyncGroq = Depends(get_openai_client),
):
    service = InterviewService(db, openai_client)
    return await service.assign_panel(
        panel_user_id=payload.panel_user_id,
        candidate_id=payload.candidate_id,
        jd_id=payload.jd_id,
        stage=payload.stage,
        assigned_by=current_user["sub"],
    )


@router.get("/list")
async def list_interviews(
    status: str | None = None,
    jd_id: int | None = None,
    current_user: dict = Depends(role_required("admin")),
    db: AsyncSession = Depends(get_db),
    openai_client: AsyncGroq = Depends(get_openai_client),
):
    service = InterviewService(db, openai_client)
    return await service.get_interviews(status=status, jd_id=jd_id)


@router.get("/assigned")
async def get_assigned_candidates(
    current_user: dict = Depends(role_required("panel")),
    db: AsyncSession = Depends(get_db),
    openai_client: AsyncGroq = Depends(get_openai_client),
):
    service = InterviewService(db, openai_client)
    return await service.get_assigned_candidates(current_user["sub"])


@router.post("/{interview_id}/feedback")
async def submit_feedback(
    interview_id: str,
    payload: FeedbackSubmit,
    current_user: dict = Depends(role_required("panel")),
    db: AsyncSession = Depends(get_db),
    openai_client: AsyncGroq = Depends(get_openai_client),
):
    service = InterviewService(db, openai_client)
    return await service.submit_feedback(
        interview_id=interview_id,
        panel_user_id=current_user["sub"],
        feedback_data=payload.model_dump(),
    )
