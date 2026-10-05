from typing import List, Dict, Any, Optional
from app.ai.job_matcher import job_matcher
from app.core.config import settings


class Recommender:
    """
    Recommendation engine for personalized job and internship opportunities.
    Ranks active/published opportunities by explainable match score.
    """

    def rank_jobs(
        self,
        candidate_skills: List[str],
        candidate_text: str,
        candidate_experience_level: Optional[str],
        candidate_has_profile: bool,
        jobs: List[Any],
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Rank a list of active job instances for a candidate.
        """
        scored_jobs = []

        for job in jobs:
            # Defensive check: skip if not active or not published
            if not getattr(job, "is_active", True) or not getattr(job, "is_published", True):
                continue

            match_result = job_matcher.match(
                opportunity_title=job.title,
                opportunity_description=job.description,
                opportunity_requirements=getattr(job, "requirements", None),
                opportunity_skills=getattr(job, "skills", None),
                opportunity_experience_level=getattr(job, "experience_level", None),
                candidate_skills=candidate_skills,
                candidate_text=candidate_text,
                candidate_experience_level=candidate_experience_level,
                candidate_has_profile=candidate_has_profile,
            )

            scored_jobs.append({
                "job_id": job.id,
                "title": job.title,
                "company_id": job.company_id,
                "company_name": job.company.name if job.company else "Unknown Company",
                "location": job.location,
                "employment_type": job.employment_type,
                "experience_level": job.experience_level,
                "salary_min": float(job.salary_min) if job.salary_min is not None else None,
                "salary_max": float(job.salary_max) if job.salary_max is not None else None,
                "salary_currency": job.salary_currency,
                "match_score": match_result["match_score"],
                "matched_skills": match_result["matched_skills"],
                "missing_skills": match_result["missing_skills"][:5],
                "matching_reasons": match_result["matching_reasons"],
                "created_at": getattr(job, "created_at", None),
            })

        # Sort descending by match_score, then created_at if available
        scored_jobs.sort(
            key=lambda x: (x["match_score"], x["created_at"] or ""),
            reverse=True
        )

        return scored_jobs[:limit]

    def rank_internships(
        self,
        candidate_skills: List[str],
        candidate_text: str,
        candidate_experience_level: Optional[str],
        candidate_has_profile: bool,
        internships: List[Any],
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Rank a list of active internship instances for a candidate.
        """
        scored_internships = []

        for internship in internships:
            # Defensive check: skip if not active or not published
            if not getattr(internship, "is_active", True) or not getattr(internship, "is_published", True):
                continue

            match_result = job_matcher.match(
                opportunity_title=internship.title,
                opportunity_description=internship.description,
                opportunity_requirements=getattr(internship, "requirements", None),
                opportunity_skills=getattr(internship, "skills", None),
                opportunity_experience_level="Intern",
                candidate_skills=candidate_skills,
                candidate_text=candidate_text,
                candidate_experience_level=candidate_experience_level,
                candidate_has_profile=candidate_has_profile,
            )

            scored_internships.append({
                "internship_id": internship.id,
                "title": internship.title,
                "company_id": internship.company_id,
                "company_name": internship.company.name if internship.company else "Unknown Company",
                "location": internship.location,
                "duration": internship.duration,
                "stipend": internship.stipend,
                "stipend_min": float(internship.stipend_min) if getattr(internship, "stipend_min", None) is not None else None,
                "stipend_max": float(internship.stipend_max) if getattr(internship, "stipend_max", None) is not None else None,
                "match_score": match_result["match_score"],
                "matched_skills": match_result["matched_skills"],
                "missing_skills": match_result["missing_skills"][:5],
                "matching_reasons": match_result["matching_reasons"],
                "created_at": getattr(internship, "created_at", None),
            })

        scored_internships.sort(
            key=lambda x: (x["match_score"], x["created_at"] or ""),
            reverse=True
        )

        return scored_internships[:limit]


recommender = Recommender()
