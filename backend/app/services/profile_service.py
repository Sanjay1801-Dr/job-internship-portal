from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.profile import (
    Certification,
    Education,
    JobseekerProfile,
    JobseekerSkill,
    Project,
    Skill,
    WorkExperience,
)
from app.models.user import User
from app.schemas.profile import (
    CertificationCreate,
    CertificationUpdate,
    EducationCreate,
    EducationUpdate,
    JobseekerSkillCreate,
    JobseekerSkillUpdate,
    ProfileCompletionResponse,
    ProfileCreate,
    ProfileUpdate,
    ProjectCreate,
    ProjectUpdate,
    WorkExperienceCreate,
    WorkExperienceUpdate,
)


class ProfileService:
    # ==========================================================================
    # Profile Lifecycle
    # ==========================================================================

    @staticmethod
    def get_by_user_id(db: Session, user_id: int) -> Optional[JobseekerProfile]:
        """
        Load candidate profile with all related entities eager-loaded.
        """
        stmt = (
            select(JobseekerProfile)
            .where(JobseekerProfile.user_id == user_id)
            .options(
                selectinload(JobseekerProfile.skills).selectinload(JobseekerSkill.skill),
                selectinload(JobseekerProfile.educations),
                selectinload(JobseekerProfile.experiences),
                selectinload(JobseekerProfile.projects),
                selectinload(JobseekerProfile.certifications),
            )
        )
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def create_profile(
        db: Session,
        user_id: int,
        profile_in: ProfileCreate,
    ) -> JobseekerProfile:
        """
        Create unique profile for authenticated job seeker.
        """
        existing = db.execute(
            select(JobseekerProfile).where(JobseekerProfile.user_id == user_id)
        ).scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Jobseeker profile already exists for this user.",
            )

        data = profile_in.model_dump(exclude_unset=True)
        profile = JobseekerProfile(user_id=user_id, **data)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return ProfileService.get_by_user_id(db, user_id=user_id)  # Returns fully loaded

    @staticmethod
    def update_profile(
        db: Session,
        profile: JobseekerProfile,
        profile_in: ProfileUpdate,
    ) -> JobseekerProfile:
        """
        Update candidate profile scalar attributes.
        """
        update_data = profile_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(profile, key, value)

        db.add(profile)
        db.commit()
        db.refresh(profile)
        return ProfileService.get_by_user_id(db, user_id=profile.user_id)

    @staticmethod
    def delete_profile(db: Session, profile: JobseekerProfile) -> None:
        """
        Delete candidate profile and cascade all related child records.
        """
        db.delete(profile)
        db.commit()

    # ==========================================================================
    # Profile Completion Score Engine
    # ==========================================================================

    @staticmethod
    def calculate_completion(
        profile: Optional[JobseekerProfile],
        user: Optional[User] = None,
    ) -> ProfileCompletionResponse:
        """
        Calculates a deterministic 0 - 100% completion score.
        Formula:
          - Basic Information: 10% (phone or DOB or user.phone)
          - Headline: 10%
          - About / Summary: 10%
          - Location: 10% (location string or city/country)
          - Skills: 15% (>= 1 skill)
          - Education: 15% (>= 1 education)
          - Work Experience: 15% (>= 1 experience)
          - Projects: 5% (>= 1 project)
          - Certifications: 5% (>= 1 certification)
          - Professional Links: 5% (website, linkedin, github, or portfolio)
          Total: 100%
        """
        if not profile:
            return ProfileCompletionResponse(
                completion_percentage=0,
                breakdown={
                    "basic_info": {"earned": 0, "max": 10, "completed": False},
                    "headline": {"earned": 0, "max": 10, "completed": False},
                    "about": {"earned": 0, "max": 10, "completed": False},
                    "location": {"earned": 0, "max": 10, "completed": False},
                    "skills": {"earned": 0, "max": 15, "completed": False},
                    "education": {"earned": 0, "max": 15, "completed": False},
                    "experience": {"earned": 0, "max": 15, "completed": False},
                    "projects": {"earned": 0, "max": 5, "completed": False},
                    "certifications": {"earned": 0, "max": 5, "completed": False},
                    "professional_links": {"earned": 0, "max": 5, "completed": False},
                },
                missing_sections=[
                    "basic_info",
                    "headline",
                    "about",
                    "location",
                    "skills",
                    "education",
                    "experience",
                    "projects",
                    "certifications",
                    "professional_links",
                ],
            )

        breakdown: Dict[str, Dict[str, Any]] = {}
        missing_sections: List[str] = []
        score = 0

        # 1. Basic Info (10%)
        has_basic = bool(
            profile.phone
            or profile.date_of_birth
            or (user and user.phone)
        )
        breakdown["basic_info"] = {"earned": 10 if has_basic else 0, "max": 10, "completed": has_basic}
        if has_basic:
            score += 10
        else:
            missing_sections.append("basic_info")

        # 2. Headline (10%)
        has_headline = bool(profile.headline and profile.headline.strip())
        breakdown["headline"] = {"earned": 10 if has_headline else 0, "max": 10, "completed": has_headline}
        if has_headline:
            score += 10
        else:
            missing_sections.append("headline")

        # 3. About Section (10%)
        has_about = bool(profile.about and profile.about.strip())
        breakdown["about"] = {"earned": 10 if has_about else 0, "max": 10, "completed": has_about}
        if has_about:
            score += 10
        else:
            missing_sections.append("about")

        # 4. Location (10%)
        has_location = bool(
            (profile.location and profile.location.strip())
            or (profile.city and profile.country)
        )
        breakdown["location"] = {"earned": 10 if has_location else 0, "max": 10, "completed": has_location}
        if has_location:
            score += 10
        else:
            missing_sections.append("location")

        # 5. Skills (15%)
        has_skills = bool(profile.skills and len(profile.skills) > 0)
        breakdown["skills"] = {"earned": 15 if has_skills else 0, "max": 15, "completed": has_skills}
        if has_skills:
            score += 15
        else:
            missing_sections.append("skills")

        # 6. Education (15%)
        has_education = bool(profile.educations and len(profile.educations) > 0)
        breakdown["education"] = {"earned": 15 if has_education else 0, "max": 15, "completed": has_education}
        if has_education:
            score += 15
        else:
            missing_sections.append("education")

        # 7. Experience (15%)
        has_experience = bool(profile.experiences and len(profile.experiences) > 0)
        breakdown["experience"] = {"earned": 15 if has_experience else 0, "max": 15, "completed": has_experience}
        if has_experience:
            score += 15
        else:
            missing_sections.append("experience")

        # 8. Projects (5%)
        has_projects = bool(profile.projects and len(profile.projects) > 0)
        breakdown["projects"] = {"earned": 5 if has_projects else 0, "max": 5, "completed": has_projects}
        if has_projects:
            score += 5
        else:
            missing_sections.append("projects")

        # 9. Certifications (5%)
        has_certifications = bool(profile.certifications and len(profile.certifications) > 0)
        breakdown["certifications"] = {"earned": 5 if has_certifications else 0, "max": 5, "completed": has_certifications}
        if has_certifications:
            score += 5
        else:
            missing_sections.append("certifications")

        # 10. Professional Links (5%)
        has_links = bool(
            profile.website_url
            or profile.linkedin_url
            or profile.github_url
            or profile.portfolio_url
        )
        breakdown["professional_links"] = {"earned": 5 if has_links else 0, "max": 5, "completed": has_links}
        if has_links:
            score += 5
        else:
            missing_sections.append("professional_links")

        return ProfileCompletionResponse(
            completion_percentage=min(score, 100),
            breakdown=breakdown,
            missing_sections=missing_sections,
        )

    # ==========================================================================
    # Skills Management
    # ==========================================================================

    @staticmethod
    def add_skill(
        db: Session,
        profile_id: int,
        skill_in: JobseekerSkillCreate,
    ) -> JobseekerSkill:
        cleaned_name = skill_in.name.strip()
        if not cleaned_name:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Skill name cannot be empty.",
            )

        # Lookup or create standardized skill
        stmt = select(Skill).where(func.lower(Skill.name) == cleaned_name.lower())
        skill = db.execute(stmt).scalar_one_or_none()
        if not skill:
            skill = Skill(name=cleaned_name.title())
            db.add(skill)
            db.flush()

        # Prevent duplicate assignment for profile
        dup_stmt = select(JobseekerSkill).where(
            JobseekerSkill.profile_id == profile_id,
            JobseekerSkill.skill_id == skill.id,
        )
        if db.execute(dup_stmt).scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Skill '{skill.name}' is already assigned to your profile.",
            )

        item = JobseekerSkill(
            profile_id=profile_id,
            skill_id=skill.id,
            proficiency_level=skill_in.proficiency_level,
            years_of_experience=skill_in.years_of_experience,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_skill(
        db: Session,
        profile_id: int,
        skill_id: int,
        skill_in: JobseekerSkillUpdate,
    ) -> JobseekerSkill:
        # Match by skill_id (the Skill's ID) and profile_id
        stmt = select(JobseekerSkill).where(
            JobseekerSkill.profile_id == profile_id,
            JobseekerSkill.skill_id == skill_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill with ID {skill_id} not found on this profile.",
            )

        if skill_in.proficiency_level is not None:
            item.proficiency_level = skill_in.proficiency_level
        if skill_in.years_of_experience is not None:
            item.years_of_experience = skill_in.years_of_experience

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_skill(db: Session, profile_id: int, skill_id: int) -> None:
        stmt = select(JobseekerSkill).where(
            JobseekerSkill.profile_id == profile_id,
            JobseekerSkill.skill_id == skill_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill with ID {skill_id} not found on this profile.",
            )
        db.delete(item)
        db.commit()

    # ==========================================================================
    # Education Management
    # ==========================================================================

    @staticmethod
    def add_education(
        db: Session,
        profile_id: int,
        edu_in: EducationCreate,
    ) -> Education:
        item = Education(profile_id=profile_id, **edu_in.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_education(
        db: Session,
        profile_id: int,
        education_id: int,
        edu_in: EducationUpdate,
    ) -> Education:
        stmt = select(Education).where(
            Education.id == education_id,
            Education.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Education entry with ID {education_id} not found on this profile.",
            )

        update_data = edu_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_education(db: Session, profile_id: int, education_id: int) -> None:
        stmt = select(Education).where(
            Education.id == education_id,
            Education.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Education entry with ID {education_id} not found on this profile.",
            )
        db.delete(item)
        db.commit()

    # ==========================================================================
    # Work Experience Management
    # ==========================================================================

    @staticmethod
    def add_experience(
        db: Session,
        profile_id: int,
        exp_in: WorkExperienceCreate,
    ) -> WorkExperience:
        item = WorkExperience(profile_id=profile_id, **exp_in.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_experience(
        db: Session,
        profile_id: int,
        experience_id: int,
        exp_in: WorkExperienceUpdate,
    ) -> WorkExperience:
        stmt = select(WorkExperience).where(
            WorkExperience.id == experience_id,
            WorkExperience.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work experience entry with ID {experience_id} not found on this profile.",
            )

        update_data = exp_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_experience(db: Session, profile_id: int, experience_id: int) -> None:
        stmt = select(WorkExperience).where(
            WorkExperience.id == experience_id,
            WorkExperience.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Work experience entry with ID {experience_id} not found on this profile.",
            )
        db.delete(item)
        db.commit()

    # ==========================================================================
    # Project Management
    # ==========================================================================

    @staticmethod
    def add_project(
        db: Session,
        profile_id: int,
        proj_in: ProjectCreate,
    ) -> Project:
        item = Project(profile_id=profile_id, **proj_in.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_project(
        db: Session,
        profile_id: int,
        project_id: int,
        proj_in: ProjectUpdate,
    ) -> Project:
        stmt = select(Project).where(
            Project.id == project_id,
            Project.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID {project_id} not found on this profile.",
            )

        update_data = proj_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_project(db: Session, profile_id: int, project_id: int) -> None:
        stmt = select(Project).where(
            Project.id == project_id,
            Project.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID {project_id} not found on this profile.",
            )
        db.delete(item)
        db.commit()

    # ==========================================================================
    # Certification Management
    # ==========================================================================

    @staticmethod
    def add_certification(
        db: Session,
        profile_id: int,
        cert_in: CertificationCreate,
    ) -> Certification:
        item = Certification(profile_id=profile_id, **cert_in.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_certification(
        db: Session,
        profile_id: int,
        certification_id: int,
        cert_in: CertificationUpdate,
    ) -> Certification:
        stmt = select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Certification with ID {certification_id} not found on this profile.",
            )

        update_data = cert_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete_certification(db: Session, profile_id: int, certification_id: int) -> None:
        stmt = select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == profile_id,
        )
        item = db.execute(stmt).scalar_one_or_none()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Certification with ID {certification_id} not found on this profile.",
            )
        db.delete(item)
        db.commit()


profile_service = ProfileService()
