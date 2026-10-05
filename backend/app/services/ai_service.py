from typing import Optional, List, Tuple, Dict, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from fastapi import HTTPException, status

from app.core.config import settings
from app.models.user import User, UserRole
from app.models.resume import Resume
from app.models.job import Job
from app.models.internship import Internship
from app.models.profile import JobseekerProfile, JobseekerSkill
from app.services.storage_service import local_storage_service
from app.ai.resume_parser import resume_parser
from app.ai.resume_analyzer import resume_analyzer
from app.ai.skill_extractor import skill_extractor
from app.ai.job_matcher import job_matcher
from app.ai.recommender import recommender
from app.schemas.ai import (
    ResumeAnalysisResponse,
    MatchResponse,
    SkillGapResponse,
    JobRecommendationResponse,
    JobRecommendationItem,
    InternshipRecommendationResponse,
    InternshipRecommendationItem,
)


class AIService:
    """
    Core AI & NLP application service.
    Orchestrates resume analysis, skill extraction, candidate-to-opportunity matching,
    skill-gap analysis, and recommendation ranking with strict RBAC enforcement.
    """

    def _check_ai_enabled(self):
        """Verify AI functionality is enabled in application settings."""
        if not getattr(settings, "AI_ENABLED", True):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI services are currently disabled."
            )

    def analyze_resume(
        self,
        db: Session,
        resume_id: int,
        user: User
    ) -> ResumeAnalysisResponse:
        """
        Analyze a candidate resume document with security checks.
        Only the resume owner or administrators may analyze the resume.
        Recruiters cannot arbitrarily inspect private candidate resumes.
        """
        self._check_ai_enabled()

        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found."
            )

        # Strict ownership verification
        if resume.user_id != user.id and user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to analyze another candidate's resume."
            )

        # Read binary file from secure storage
        try:
            content = local_storage_service.read_file(resume.storage_path)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume physical file not found in storage."
            )

        # Extract text using parser
        extracted_text = resume_parser.extract_text_from_bytes(
            content,
            file_extension=resume.file_extension
        )

        # Perform NLP analysis
        analysis = resume_analyzer.analyze_resume_text(extracted_text)

        return ResumeAnalysisResponse(
            resume_id=resume.id,
            original_filename=resume.original_filename,
            skills=analysis["skills"],
            categorized_skills=analysis["categorized_skills"],
            experience_level=analysis["experience_level"],
            education_keywords=analysis["education_keywords"],
            technical_keywords=analysis["technical_keywords"],
            strengths=analysis["strengths"],
            improvement_areas=analysis["improvement_areas"],
            resume_quality_score=analysis["resume_quality_score"],
            quality_breakdown=analysis["quality_breakdown"],
            word_count=analysis["word_count"],
        )

    def get_candidate_context(
        self,
        db: Session,
        user: User,
        resume_id: Optional[int] = None
    ) -> Tuple[List[str], str, Optional[str], bool]:
        """
        Retrieve candidate background context (skills, text, experience level, profile presence).
        Combines resume data with JobseekerProfile if available.
        """
        candidate_skills: List[str] = []
        candidate_text_parts: List[str] = []
        experience_level: Optional[str] = None
        has_profile = False

        # 1. Inspect resume (either specified or user's default resume)
        target_resume = None
        if resume_id is not None:
            target_resume = db.query(Resume).filter(Resume.id == resume_id).first()
            if not target_resume:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Specified resume not found."
                )
            if target_resume.user_id != user.id and user.role != UserRole.ADMIN:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to use another candidate's resume."
                )
        else:
            # Look for default resume
            target_resume = (
                db.query(Resume)
                .filter(Resume.user_id == user.id, Resume.is_default.is_(True))
                .first()
            )
            # Fallback to any recent resume if no default marked
            if not target_resume:
                target_resume = (
                    db.query(Resume)
                    .filter(Resume.user_id == user.id)
                    .order_by(Resume.uploaded_at.desc())
                    .first()
                )

        if target_resume:
            try:
                content = local_storage_service.read_file(target_resume.storage_path)
                resume_text = resume_parser.extract_text_from_bytes(
                    content,
                    file_extension=target_resume.file_extension
                )
                if resume_text:
                    candidate_text_parts.append(resume_text)
                    resume_skills = skill_extractor.extract_skills(resume_text)
                    candidate_skills.extend(resume_skills)
                    experience_level = resume_analyzer.determine_experience_level(resume_text)
            except Exception:
                pass

        # 2. Inspect JobseekerProfile
        profile = (
            db.query(JobseekerProfile)
            .options(
                selectinload(JobseekerProfile.skills).joinedload(JobseekerSkill.skill),
                selectinload(JobseekerProfile.experiences),
                selectinload(JobseekerProfile.educations),
                selectinload(JobseekerProfile.projects),
            )
            .filter(JobseekerProfile.user_id == user.id)
            .first()
        )

        if profile:
            has_profile = True
            # Profile skills
            if profile.skills:
                for ps in profile.skills:
                    if hasattr(ps, "skill") and ps.skill and ps.skill.name:
                        candidate_skills.append(ps.skill.name)
                    elif hasattr(ps, "skill_name") and ps.skill_name:
                        candidate_skills.append(ps.skill_name)

            # Profile headline & about
            if profile.headline:
                candidate_text_parts.append(profile.headline)
            if profile.about:
                candidate_text_parts.append(profile.about)

            # Profile experience descriptions
            if profile.experiences:
                for exp in profile.experiences:
                    candidate_text_parts.append(f"{exp.title} at {exp.company}")
                    if exp.description:
                        candidate_text_parts.append(exp.description)
                if not experience_level or experience_level == "Unknown":
                    # Estimate from experiences count
                    if len(profile.experiences) >= 3:
                        experience_level = "Senior"
                    elif len(profile.experiences) >= 1:
                        experience_level = "Intermediate"
                    else:
                        experience_level = "Junior"

            # Profile projects
            if profile.projects:
                for proj in profile.projects:
                    candidate_text_parts.append(proj.title)
                    if proj.description:
                        candidate_text_parts.append(proj.description)
                    if proj.technologies:
                        for tech in proj.technologies:
                            candidate_skills.append(tech)

        deduped_skills = skill_extractor.normalize_skill_list(candidate_skills)
        full_candidate_text = "\n".join(candidate_text_parts).strip()

        return deduped_skills, full_candidate_text, experience_level, has_profile

    def match_job(
        self,
        db: Session,
        job_id: int,
        user: User,
        resume_id: Optional[int] = None
    ) -> MatchResponse:
        """Calculate match score and explainable reasons for a job."""
        self._check_ai_enabled()

        job = (
            db.query(Job)
            .options(joinedload(Job.company))
            .filter(Job.id == job_id)
            .first()
        )
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found."
            )

        cand_skills, cand_text, cand_exp, has_profile = self.get_candidate_context(
            db, user, resume_id
        )

        result = job_matcher.match(
            opportunity_title=job.title,
            opportunity_description=job.description,
            opportunity_requirements=job.requirements,
            opportunity_skills=job.skills,
            opportunity_experience_level=job.experience_level,
            candidate_skills=cand_skills,
            candidate_text=cand_text,
            candidate_experience_level=cand_exp,
            candidate_has_profile=has_profile,
        )

        return MatchResponse(
            match_score=result["match_score"],
            matched_skills=result["matched_skills"],
            missing_skills=result["missing_skills"],
            matching_reasons=result["matching_reasons"],
            improvement_suggestions=result["improvement_suggestions"],
            score_breakdown=result["score_breakdown"],
            target_type="JOB",
            target_id=job.id,
            target_title=job.title,
        )

    def match_internship(
        self,
        db: Session,
        internship_id: int,
        user: User,
        resume_id: Optional[int] = None
    ) -> MatchResponse:
        """Calculate match score and explainable reasons for an internship."""
        self._check_ai_enabled()

        internship = (
            db.query(Internship)
            .options(joinedload(Internship.company))
            .filter(Internship.id == internship_id)
            .first()
        )
        if not internship:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Internship not found."
            )

        cand_skills, cand_text, cand_exp, has_profile = self.get_candidate_context(
            db, user, resume_id
        )

        result = job_matcher.match(
            opportunity_title=internship.title,
            opportunity_description=internship.description,
            opportunity_requirements=internship.requirements,
            opportunity_skills=internship.skills,
            opportunity_experience_level="Intern",
            candidate_skills=cand_skills,
            candidate_text=cand_text,
            candidate_experience_level=cand_exp or "Junior",
            candidate_has_profile=has_profile,
        )

        return MatchResponse(
            match_score=result["match_score"],
            matched_skills=result["matched_skills"],
            missing_skills=result["missing_skills"],
            matching_reasons=result["matching_reasons"],
            improvement_suggestions=result["improvement_suggestions"],
            score_breakdown=result["score_breakdown"],
            target_type="INTERNSHIP",
            target_id=internship.id,
            target_title=internship.title,
        )

    def analyze_skill_gap_job(
        self,
        db: Session,
        job_id: int,
        user: User,
        resume_id: Optional[int] = None
    ) -> SkillGapResponse:
        """Analyze skill gap for a specific job."""
        self._check_ai_enabled()

        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found."
            )

        cand_skills, _, _, _ = self.get_candidate_context(db, user, resume_id)

        result = job_matcher.analyze_skill_gap(
            opportunity_title=job.title,
            opportunity_description=job.description,
            opportunity_requirements=job.requirements,
            opportunity_skills=job.skills,
            candidate_skills=cand_skills,
        )

        return SkillGapResponse(
            target_type="JOB",
            target_id=job.id,
            target_title=job.title,
            current_skills=result["current_skills"],
            required_skills=result["required_skills"],
            matched_skills=result["matched_skills"],
            missing_skills=result["missing_skills"],
            suggested_learning_areas=result["suggested_learning_areas"],
            match_percentage=result["match_percentage"],
        )

    def analyze_skill_gap_internship(
        self,
        db: Session,
        internship_id: int,
        user: User,
        resume_id: Optional[int] = None
    ) -> SkillGapResponse:
        """Analyze skill gap for a specific internship."""
        self._check_ai_enabled()

        internship = db.query(Internship).filter(Internship.id == internship_id).first()
        if not internship:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Internship not found."
            )

        cand_skills, _, _, _ = self.get_candidate_context(db, user, resume_id)

        result = job_matcher.analyze_skill_gap(
            opportunity_title=internship.title,
            opportunity_description=internship.description,
            opportunity_requirements=internship.requirements,
            opportunity_skills=internship.skills,
            candidate_skills=cand_skills,
        )

        return SkillGapResponse(
            target_type="INTERNSHIP",
            target_id=internship.id,
            target_title=internship.title,
            current_skills=result["current_skills"],
            required_skills=result["required_skills"],
            matched_skills=result["matched_skills"],
            missing_skills=result["missing_skills"],
            suggested_learning_areas=result["suggested_learning_areas"],
            match_percentage=result["match_percentage"],
        )

    def get_job_recommendations(
        self,
        db: Session,
        user: User,
        limit: int = 10
    ) -> JobRecommendationResponse:
        """Get personalized job recommendations for candidate."""
        self._check_ai_enabled()

        cand_skills, cand_text, cand_exp, has_profile = self.get_candidate_context(
            db, user
        )

        pool_limit = getattr(settings, "AI_RECOMMENDATION_LIMIT", 50)
        jobs = (
            db.query(Job)
            .options(joinedload(Job.company))
            .filter(Job.is_active.is_(True), Job.is_published.is_(True))
            .order_by(Job.created_at.desc())
            .limit(pool_limit)
            .all()
        )

        ranked = recommender.rank_jobs(
            candidate_skills=cand_skills,
            candidate_text=cand_text,
            candidate_experience_level=cand_exp,
            candidate_has_profile=has_profile,
            jobs=jobs,
            limit=limit,
        )

        items = [JobRecommendationItem(**r) for r in ranked]
        return JobRecommendationResponse(items=items, total=len(items))

    def get_internship_recommendations(
        self,
        db: Session,
        user: User,
        limit: int = 10
    ) -> InternshipRecommendationResponse:
        """Get personalized internship recommendations for candidate."""
        self._check_ai_enabled()

        cand_skills, cand_text, cand_exp, has_profile = self.get_candidate_context(
            db, user
        )

        pool_limit = getattr(settings, "AI_RECOMMENDATION_LIMIT", 50)
        internships = (
            db.query(Internship)
            .options(joinedload(Internship.company))
            .filter(Internship.is_active.is_(True), Internship.is_published.is_(True))
            .order_by(Internship.created_at.desc())
            .limit(pool_limit)
            .all()
        )

        ranked = recommender.rank_internships(
            candidate_skills=cand_skills,
            candidate_text=cand_text,
            candidate_experience_level=cand_exp,
            candidate_has_profile=has_profile,
            internships=internships,
            limit=limit,
        )

        items = [InternshipRecommendationItem(**r) for r in ranked]
        return InternshipRecommendationResponse(items=items, total=len(items))


ai_service = AIService()
