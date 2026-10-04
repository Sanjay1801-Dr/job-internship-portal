from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_job_seeker
from app.database.session import get_db
from app.models.user import User
from app.schemas.profile import (
    CertificationCreate,
    CertificationResponse,
    CertificationUpdate,
    EducationCreate,
    EducationResponse,
    EducationUpdate,
    JobseekerSkillCreate,
    JobseekerSkillResponse,
    JobseekerSkillUpdate,
    ProfileCompletionResponse,
    ProfileCreate,
    ProfileResponse,
    ProfileUpdate,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
    WorkExperienceCreate,
    WorkExperienceResponse,
    WorkExperienceUpdate,
)
from app.services.profile_service import profile_service

router = APIRouter(prefix="/profile", tags=["Jobseeker Profile"])

DbSession = Annotated[Session, Depends(get_db)]
JobSeekerUser = Annotated[User, Depends(require_job_seeker)]


def _get_profile_or_404(db: Session, user_id: int):
    profile = profile_service.get_by_user_id(db, user_id=user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Jobseeker profile not found. Please create your profile first.",
        )
    return profile


def _build_profile_response(profile, user: User) -> ProfileResponse:
    completion = profile_service.calculate_completion(profile, user=user)
    resp = ProfileResponse.model_validate(profile)
    resp.completion_percentage = completion.completion_percentage
    return resp


# ==============================================================================
# 1. Main Profile Endpoints
# ==============================================================================

@router.get(
    "/me",
    response_model=ProfileResponse,
    summary="Get my profile",
    description="Retrieve the authenticated job seeker's profile with all sections and completion score.",
)
def get_my_profile(current_user: JobSeekerUser, db: DbSession) -> ProfileResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return _build_profile_response(profile, user=current_user)


@router.post(
    "",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create profile",
    description="Initialize a new professional profile for the authenticated job seeker.",
)
def create_my_profile(
    profile_in: ProfileCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> ProfileResponse:
    profile = profile_service.create_profile(
        db,
        user_id=current_user.id,
        profile_in=profile_in,
    )
    return _build_profile_response(profile, user=current_user)


@router.put(
    "/me",
    response_model=ProfileResponse,
    summary="Update my profile",
    description="Update basic information, bio, location, and social links.",
)
def update_my_profile(
    profile_in: ProfileUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> ProfileResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    updated = profile_service.update_profile(
        db,
        profile=profile,
        profile_in=profile_in,
    )
    return _build_profile_response(updated, user=current_user)


@router.delete(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete my profile",
    description="Permanently delete candidate profile and all associated data.",
)
def delete_my_profile(current_user: JobSeekerUser, db: DbSession) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_profile(db, profile=profile)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/me/completion",
    response_model=ProfileCompletionResponse,
    summary="Get profile completion score",
    description="Calculates 0 - 100% completion score with category breakdown and missing items.",
)
def get_profile_completion(current_user: JobSeekerUser, db: DbSession) -> ProfileCompletionResponse:
    profile = profile_service.get_by_user_id(db, user_id=current_user.id)
    return profile_service.calculate_completion(profile, user=current_user)


# ==============================================================================
# 2. Skills Endpoints
# ==============================================================================

@router.get(
    "/me/skills",
    response_model=List[JobseekerSkillResponse],
    summary="Get profile skills",
)
def get_my_skills(current_user: JobSeekerUser, db: DbSession) -> List[JobseekerSkillResponse]:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return [JobseekerSkillResponse.model_validate(s) for s in profile.skills]


@router.post(
    "/me/skills",
    response_model=JobseekerSkillResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add skill to profile",
)
def add_my_skill(
    skill_in: JobseekerSkillCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> JobseekerSkillResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.add_skill(db, profile_id=profile.id, skill_in=skill_in)
    return JobseekerSkillResponse.model_validate(item)


@router.put(
    "/me/skills/{skill_id}",
    response_model=JobseekerSkillResponse,
    summary="Update skill proficiency",
)
def update_my_skill(
    skill_id: int,
    skill_in: JobseekerSkillUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> JobseekerSkillResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.update_skill(
        db,
        profile_id=profile.id,
        skill_id=skill_id,
        skill_in=skill_in,
    )
    return JobseekerSkillResponse.model_validate(item)


@router.delete(
    "/me/skills/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove skill from profile",
)
def delete_my_skill(
    skill_id: int,
    current_user: JobSeekerUser,
    db: DbSession,
) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_skill(db, profile_id=profile.id, skill_id=skill_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==============================================================================
# 3. Education Endpoints
# ==============================================================================

@router.get(
    "/me/education",
    response_model=List[EducationResponse],
    summary="Get education records",
)
def get_my_education(current_user: JobSeekerUser, db: DbSession) -> List[EducationResponse]:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return [EducationResponse.model_validate(e) for e in profile.educations]


@router.post(
    "/me/education",
    response_model=EducationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add education record",
)
def add_my_education(
    edu_in: EducationCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> EducationResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.add_education(db, profile_id=profile.id, edu_in=edu_in)
    return EducationResponse.model_validate(item)


@router.put(
    "/me/education/{education_id}",
    response_model=EducationResponse,
    summary="Update education record",
)
def update_my_education(
    education_id: int,
    edu_in: EducationUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> EducationResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.update_education(
        db,
        profile_id=profile.id,
        education_id=education_id,
        edu_in=edu_in,
    )
    return EducationResponse.model_validate(item)


@router.delete(
    "/me/education/{education_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete education record",
)
def delete_my_education(
    education_id: int,
    current_user: JobSeekerUser,
    db: DbSession,
) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_education(db, profile_id=profile.id, education_id=education_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==============================================================================
# 4. Work Experience Endpoints
# ==============================================================================

@router.get(
    "/me/experience",
    response_model=List[WorkExperienceResponse],
    summary="Get work experience records",
)
def get_my_experience(current_user: JobSeekerUser, db: DbSession) -> List[WorkExperienceResponse]:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return [WorkExperienceResponse.model_validate(w) for w in profile.experiences]


@router.post(
    "/me/experience",
    response_model=WorkExperienceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add work experience record",
)
def add_my_experience(
    exp_in: WorkExperienceCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> WorkExperienceResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.add_experience(db, profile_id=profile.id, exp_in=exp_in)
    return WorkExperienceResponse.model_validate(item)


@router.put(
    "/me/experience/{experience_id}",
    response_model=WorkExperienceResponse,
    summary="Update work experience record",
)
def update_my_experience(
    experience_id: int,
    exp_in: WorkExperienceUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> WorkExperienceResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.update_experience(
        db,
        profile_id=profile.id,
        experience_id=experience_id,
        exp_in=exp_in,
    )
    return WorkExperienceResponse.model_validate(item)


@router.delete(
    "/me/experience/{experience_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete work experience record",
)
def delete_my_experience(
    experience_id: int,
    current_user: JobSeekerUser,
    db: DbSession,
) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_experience(db, profile_id=profile.id, experience_id=experience_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==============================================================================
# 5. Projects Endpoints
# ==============================================================================

@router.get(
    "/me/projects",
    response_model=List[ProjectResponse],
    summary="Get project records",
)
def get_my_projects(current_user: JobSeekerUser, db: DbSession) -> List[ProjectResponse]:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return [ProjectResponse.model_validate(p) for p in profile.projects]


@router.post(
    "/me/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add project record",
)
def add_my_project(
    proj_in: ProjectCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> ProjectResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.add_project(db, profile_id=profile.id, proj_in=proj_in)
    return ProjectResponse.model_validate(item)


@router.put(
    "/me/projects/{project_id}",
    response_model=ProjectResponse,
    summary="Update project record",
)
def update_my_project(
    project_id: int,
    proj_in: ProjectUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> ProjectResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.update_project(
        db,
        profile_id=profile.id,
        project_id=project_id,
        proj_in=proj_in,
    )
    return ProjectResponse.model_validate(item)


@router.delete(
    "/me/projects/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project record",
)
def delete_my_project(
    project_id: int,
    current_user: JobSeekerUser,
    db: DbSession,
) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_project(db, profile_id=profile.id, project_id=project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==============================================================================
# 6. Certifications Endpoints
# ==============================================================================

@router.get(
    "/me/certifications",
    response_model=List[CertificationResponse],
    summary="Get certification records",
)
def get_my_certifications(current_user: JobSeekerUser, db: DbSession) -> List[CertificationResponse]:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    return [CertificationResponse.model_validate(c) for c in profile.certifications]


@router.post(
    "/me/certifications",
    response_model=CertificationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add certification record",
)
def add_my_certification(
    cert_in: CertificationCreate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> CertificationResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.add_certification(db, profile_id=profile.id, cert_in=cert_in)
    return CertificationResponse.model_validate(item)


@router.put(
    "/me/certifications/{certification_id}",
    response_model=CertificationResponse,
    summary="Update certification record",
)
def update_my_certification(
    certification_id: int,
    cert_in: CertificationUpdate,
    current_user: JobSeekerUser,
    db: DbSession,
) -> CertificationResponse:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    item = profile_service.update_certification(
        db,
        profile_id=profile.id,
        certification_id=certification_id,
        cert_in=cert_in,
    )
    return CertificationResponse.model_validate(item)


@router.delete(
    "/me/certifications/{certification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete certification record",
)
def delete_my_certification(
    certification_id: int,
    current_user: JobSeekerUser,
    db: DbSession,
) -> Response:
    profile = _get_profile_or_404(db, user_id=current_user.id)
    profile_service.delete_certification(db, profile_id=profile.id, certification_id=certification_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
