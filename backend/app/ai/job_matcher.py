from typing import Dict, List, Any, Optional, Set
from app.ai.skill_extractor import skill_extractor
from app.ai.text_processor import text_processor


class JobMatcher:
    """
    Deterministic, explainable Job & Internship matching engine.
    Calculates weighted match scores based on:
    - Skill overlap (50%)
    - Description & Requirements TF-IDF cosine similarity (25%)
    - Experience level alignment (15%)
    - Profile completeness alignment (10%)
    """

    # Seniority hierarchy for distance calculation
    SENIORITY_RANKS = {
        "ENTRY-LEVEL": 1,
        "ENTRY": 1,
        "INTERN": 1,
        "JUNIOR": 2,
        "INTERMEDIATE": 3,
        "MID": 3,
        "MID-SENIOR": 4,
        "SENIOR": 4,
        "LEAD": 5,
        "LEAD / EXPERT": 5,
        "EXPERT": 5,
        "UNKNOWN": 2,
    }

    def extract_opportunity_skills(
        self,
        explicit_skills: Optional[List[str]],
        title: str,
        description: str,
        requirements: Optional[str] = None
    ) -> List[str]:
        """
        Combine explicit skills declared on posting with skills detected in text.
        """
        collected: Set[str] = set()

        if explicit_skills:
            for s in explicit_skills:
                norm = skill_extractor.normalize_skill(s)
                if norm:
                    collected.add(norm)

        # Also extract skills from title, description, and requirements
        full_text = f"{title}\n{description}\n{requirements or ''}"
        text_skills = skill_extractor.extract_skills(full_text)
        collected.update(text_skills)

        return sorted(list(collected))

    def calculate_experience_score(self, candidate_level: str, job_level: str) -> float:
        """
        Score experience level alignment (0.0 to 1.0).
        Exact match = 1.0; 1 rank difference = 0.8; 2 ranks = 0.5; 3+ ranks = 0.2.
        """
        cand_norm = (candidate_level or "Unknown").strip().upper()
        job_norm = (job_level or "Mid").strip().upper()

        cand_rank = self.SENIORITY_RANKS.get(cand_norm, 2)
        job_rank = self.SENIORITY_RANKS.get(job_norm, 3)

        diff = abs(cand_rank - job_rank)
        if diff == 0:
            return 1.0
        elif diff == 1:
            return 0.85
        elif diff == 2:
            return 0.60
        else:
            return 0.30

    def match(
        self,
        opportunity_title: str,
        opportunity_description: str,
        opportunity_requirements: Optional[str],
        opportunity_skills: Optional[List[str]],
        opportunity_experience_level: Optional[str],
        candidate_skills: List[str],
        candidate_text: str,
        candidate_experience_level: Optional[str] = None,
        candidate_has_profile: bool = False,
    ) -> Dict[str, Any]:
        """
        Calculate match between a candidate and an opportunity.
        Returns deterministic match score (0–100), reasons, and suggestions.
        """
        clean_cand_skills = skill_extractor.normalize_skill_list(candidate_skills)
        opp_skills = self.extract_opportunity_skills(
            opportunity_skills,
            opportunity_title,
            opportunity_description,
            opportunity_requirements
        )

        cand_skill_set = set(clean_cand_skills)
        opp_skill_set = set(opp_skills)

        # 1. Skill Match Component (50%)
        matched_skills = sorted(list(cand_skill_set.intersection(opp_skill_set)))
        missing_skills = sorted(list(opp_skill_set.difference(cand_skill_set)))

        if len(opp_skill_set) > 0:
            skill_ratio = len(matched_skills) / len(opp_skill_set)
        else:
            # If no skills required on posting, base skill ratio on whether candidate has skills
            skill_ratio = 0.8 if len(cand_skill_set) > 0 else 0.5

        skill_score = min(1.0, skill_ratio) * 100.0

        # 2. Content & Description Match Component (25%)
        opp_text = f"{opportunity_title}\n{opportunity_description}\n{opportunity_requirements or ''}"
        similarity = text_processor.compute_cosine_similarity(candidate_text, opp_text)
        # Cosine similarity on general texts is typically between 0.1 and 0.7; scale to 0-100
        content_score = min(100.0, similarity * 120.0) if similarity > 0 else 0.0

        # 3. Experience Match Component (15%)
        exp_score = self.calculate_experience_score(
            candidate_experience_level or "Unknown",
            opportunity_experience_level or "Mid"
        ) * 100.0

        # 4. Profile Match Component (10%)
        # Profile completeness provides stability and bonus
        profile_score = 90.0 if candidate_has_profile and len(clean_cand_skills) >= 3 else (60.0 if candidate_has_profile else 30.0)

        # Weighted calculation
        total_score = (
            0.50 * skill_score +
            0.25 * content_score +
            0.15 * exp_score +
            0.10 * profile_score
        )

        # If candidate has zero skills and empty text, match is 0
        if not cand_skill_set and (not candidate_text or len(candidate_text.strip()) == 0):
            final_match_score = 0
        else:
            final_match_score = int(round(max(0.0, min(100.0, total_score))))

        # Explainable reasons
        matching_reasons: List[str] = []
        if matched_skills:
            if len(matched_skills) >= 4:
                matching_reasons.append(f"Strong skill alignment: matches {len(matched_skills)} required technical competencies.")
            else:
                matching_reasons.append(f"Direct match on key skills: {', '.join(matched_skills[:3])}.")

        if content_score >= 50.0:
            matching_reasons.append("High contextual similarity between your background and the role description.")
        elif content_score >= 25.0:
            matching_reasons.append("Relevant domain keywords align with this position.")

        if exp_score >= 85.0:
            matching_reasons.append(f"Experience level aligns well with the {opportunity_experience_level or 'target'} expectation.")

        if not matching_reasons:
            if final_match_score > 0:
                matching_reasons.append("Basic role criteria match.")
            else:
                matching_reasons.append("Upload a resume or populate your profile skills to view personalized match reasons.")

        # Improvement suggestions
        improvement_suggestions: List[str] = []
        if missing_skills:
            top_missing = missing_skills[:4]
            improvement_suggestions.append(f"Learn or highlight relevant skills: {', '.join(top_missing)}.")

        if content_score < 30.0 and cand_skill_set:
            improvement_suggestions.append("Tailor your resume or project descriptions to emphasize keywords mentioned in this opportunity.")

        if not cand_skill_set:
            improvement_suggestions.append("Add technical skills to your profile or upload an updated resume to improve your match score.")

        return {
            "match_score": final_match_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "matching_reasons": matching_reasons,
            "improvement_suggestions": improvement_suggestions,
            "score_breakdown": {
                "skills_score": int(round(skill_score)),
                "content_similarity": int(round(content_score)),
                "experience_score": int(round(exp_score)),
                "profile_score": int(round(profile_score)),
            },
        }

    def analyze_skill_gap(
        self,
        opportunity_title: str,
        opportunity_description: str,
        opportunity_requirements: Optional[str],
        opportunity_skills: Optional[List[str]],
        candidate_skills: List[str],
    ) -> Dict[str, Any]:
        """
        Dedicated skill gap analysis for an opportunity.
        """
        clean_cand = skill_extractor.normalize_skill_list(candidate_skills)
        opp_skills = self.extract_opportunity_skills(
            opportunity_skills,
            opportunity_title,
            opportunity_description,
            opportunity_requirements
        )

        cand_set = set(clean_cand)
        opp_set = set(opp_skills)

        matched = sorted(list(cand_set.intersection(opp_set)))
        missing = sorted(list(opp_set.difference(cand_set)))

        suggested_learning: List[str] = []
        for skill in missing:
            suggested_learning.append(f"Explore documentation, tutorials, or projects involving {skill}.")

        if not missing:
            suggested_learning.append("You possess all key technical skills identified for this role!")

        return {
            "current_skills": clean_cand,
            "required_skills": opp_skills,
            "matched_skills": matched,
            "missing_skills": missing,
            "suggested_learning_areas": suggested_learning,
            "match_percentage": int(round((len(matched) / len(opp_skills) * 100))) if opp_skills else 100,
        }


job_matcher = JobMatcher()
