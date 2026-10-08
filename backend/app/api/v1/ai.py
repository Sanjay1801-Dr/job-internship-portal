from typing import Optional
from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_active_user
from app.core.rate_limiter import rate_limit_ai
from app.models.user import User, UserRole
from app.services.ai_service import ai_service
from app.schemas.ai import (
    AIStatusResponse,
    ResumeAnalysisResponse,
    MatchResponse,
    SkillGapResponse,
    JobRecommendationResponse,
    InternshipRecommendationResponse,
)

router = APIRouter(prefix="/ai", tags=["AI Features"])


def require_jobseeker_or_admin(current_user: User = Depends(get_current_active_user)) -> User:
    """Ensure acting user is a candidate or administrator."""
    if current_user.role not in (UserRole.JOB_SEEKER, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidates and administrators can access AI career features."
        )
    return current_user


@router.get(
    "/status",
    response_model=AIStatusResponse,
    summary="Get AI Service Status",
    description="Check whether AI services are enabled and inspect available NLP engines.",
)
def get_ai_status() -> AIStatusResponse:
    return AIStatusResponse()


@router.post(
    "/resumes/{resume_id}/analyze",
    response_model=ResumeAnalysisResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_ai)],
    summary="Analyze Resume",
    description="Extracts technical skills, experience level, education, quality score, strengths, and improvement suggestions from candidate's resume.",
)
def analyze_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> ResumeAnalysisResponse:
    return ai_service.analyze_resume(db=db, resume_id=resume_id, user=current_user)


@router.get(
    "/match/jobs/{job_id}",
    response_model=MatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Match Candidate with Job",
    description="Calculate explainable match score (0–100) between candidate's background and a job opportunity.",
)
def match_job(
    job_id: int,
    resume_id: Optional[int] = Query(None, description="Optional resume ID to use for matching; defaults to default resume or profile"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> MatchResponse:
    return ai_service.match_job(db=db, job_id=job_id, user=current_user, resume_id=resume_id)


@router.get(
    "/match/internships/{internship_id}",
    response_model=MatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Match Candidate with Internship",
    description="Calculate explainable match score (0–100) between candidate's background and an internship cohort.",
)
def match_internship(
    internship_id: int,
    resume_id: Optional[int] = Query(None, description="Optional resume ID to use for matching"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> MatchResponse:
    return ai_service.match_internship(db=db, internship_id=internship_id, user=current_user, resume_id=resume_id)


@router.get(
    "/skill-gap/jobs/{job_id}",
    response_model=SkillGapResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Job Skill Gap",
    description="Identifies matched and missing technical competencies for a job with suggested learning paths.",
)
def analyze_job_skill_gap(
    job_id: int,
    resume_id: Optional[int] = Query(None, description="Optional resume ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> SkillGapResponse:
    return ai_service.analyze_skill_gap_job(db=db, job_id=job_id, user=current_user, resume_id=resume_id)


@router.get(
    "/skill-gap/internships/{internship_id}",
    response_model=SkillGapResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Internship Skill Gap",
    description="Identifies matched and missing technical competencies for an internship with learning suggestions.",
)
def analyze_internship_skill_gap(
    internship_id: int,
    resume_id: Optional[int] = Query(None, description="Optional resume ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> SkillGapResponse:
    return ai_service.analyze_skill_gap_internship(db=db, internship_id=internship_id, user=current_user, resume_id=resume_id)


@router.get(
    "/recommendations/jobs",
    response_model=JobRecommendationResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_ai)],
    summary="Get Personalized Job Recommendations",
    description="Returns top ranked active jobs for candidate based on AI match scoring.",
)
def get_job_recommendations(
    limit: int = Query(10, ge=1, le=50, description="Maximum recommendations to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> JobRecommendationResponse:
    return ai_service.get_job_recommendations(db=db, user=current_user, limit=limit)


@router.get(
    "/recommendations/internships",
    response_model=InternshipRecommendationResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_ai)],
    summary="Get Personalized Internship Recommendations",
    description="Returns top ranked active internships for candidate based on AI match scoring.",
)
def get_internship_recommendations(
    limit: int = Query(10, ge=1, le=50, description="Maximum recommendations to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_jobseeker_or_admin),
) -> InternshipRecommendationResponse:
    return ai_service.get_internship_recommendations(db=db, user=current_user, limit=limit)
