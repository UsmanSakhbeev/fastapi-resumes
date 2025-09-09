from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.resume import Resume
from app.models.user import User
from app.schemas.resume import ResumeCreate, ResumeUpdate, ResumeRead
from app.security.jwt import get_current_user
from app.models.resume_improvement import ResumeImprovement
from app.schemas.resume import (
    ResumeCreate, ResumeUpdate, ResumeRead,
    ResumeImproveRequest, ResumeImproveResponse, ResumeImprovementRead
)


router = APIRouter(prefix="/resumes", tags=["resumes"])

def _get_own_resume_or_404(db: Session, resume_id: int, user_id: int) -> Resume:
    resume = db.execute(select(Resume).where(Resume.id == resume_id)).scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")
    if resume.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
    return resume

@router.get("", response_model=List[ResumeRead])
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    stmt = (
        select(Resume)
        .where(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    items = db.execute(stmt).scalars().all()
    return items

@router.post("", status_code=status.HTTP_201_CREATED, response_model=ResumeRead)
def create_resume(
    payload: ResumeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = Resume(user_id=current_user.id, title=payload.title, content=payload.content)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume

@router.get("/{resume_id}", response_model=ResumeRead)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = _get_own_resume_or_404(db, resume_id, current_user.id)
    return resume

@router.patch("/{resume_id}", response_model=ResumeRead)
def update_resume(
    resume_id: int,
    payload: ResumeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = _get_own_resume_or_404(db, resume_id, current_user.id)

    if payload.title is not None:
        resume.title = payload.title
    if payload.content is not None:
        resume.content = payload.content

    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume

@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = _get_own_resume_or_404(db, resume_id, current_user.id)
    db.delete(resume)
    db.commit()
    return None

@router.post("/{resume_id}/improve", response_model=ResumeImproveResponse)
def improve_resume(
    resume_id: int,
    payload: ResumeImproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = _get_own_resume_or_404(db, resume_id, current_user.id)
    text_to_improve = (payload.text or resume.content).strip()
    improved = f"{text_to_improve} [Improved]"

    rec = ResumeImprovement(
        resume_id=resume.id,
        user_id=current_user.id,
        original_text=text_to_improve,
        improved_text=improved,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return ResumeImproveResponse(resume_id=resume.id, improved_text=improved, history_id=rec.id)

@router.get("/{resume_id}/improvements", response_model=list[ResumeImprovementRead])
def list_improvements(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = _get_own_resume_or_404(db, resume_id, current_user.id)
    items = db.execute(
        select(ResumeImprovement)
        .where(ResumeImprovement.resume_id == resume.id)
        .order_by(ResumeImprovement.created_at.desc())
    ).scalars().all()
    return items