import re
from typing import Dict, List, Any, Optional, Tuple
from app.ai.skill_extractor import skill_extractor
from app.ai.text_processor import text_processor


class ResumeAnalyzer:
    """
    Explainable NLP Resume Analysis engine.
    Analyzes resume text to detect skills, determine experience level,
    extract education keywords, compute transparent quality scores,
    and generate actionable improvement suggestions.
    """

    # Education degree detection patterns
    DEGREE_PATTERNS = [
        (r"\b(ph\.?d\.?|doctorate|doctor of philosophy)\b", "Ph.D."),
        (r"\b(master(?:'s)?|m\.?s\.?|m\.?tech|m\.?b\.?a|m\.?ca)\b", "Master's Degree"),
        (r"\b(bachelor(?:'s)?|b\.?s\.?|b\.?e\.?|b\.?tech|b\.?ca|b\.?a\.?)\b", "Bachelor's Degree"),
        (r"\b(associate(?:'s)? degree)\b", "Associate Degree"),
        (r"\b(computer science|software engineering|information technology|data science)\b", "Computer Science / IT"),
    ]

    # Contact indicators
    EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    PHONE_PATTERN = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
    LINK_PATTERN = re.compile(r"\b(?:github\.com|linkedin\.com|gitlab\.com|portfolio)\b", re.IGNORECASE)

    # Experience indicators
    ACTION_VERBS = [
        "built", "developed", "architected", "designed", "implemented",
        "engineered", "optimized", "managed", "deployed", "scaled",
        "created", "spearheaded", "refactored", "automated", "delivered"
    ]

    def determine_experience_level(self, text: str) -> str:
        """
        Infer candidate experience level from resume text.
        Returns 'Entry-Level', 'Junior', 'Intermediate', 'Senior', 'Lead / Expert', or 'Unknown'.
        Does not hallucinate without textual evidence.
        """
        if not text or len(text.strip()) < 50:
            return "Unknown"

        lower = text.lower()

        # Look for explicit years of experience, e.g. "5+ years", "3 years of experience"
        years_matches = re.findall(r"(\d+)\+?\s*(?:years|yrs)(?:\s+of)?(?:\s+experience)?", lower)
        max_years = 0
        if years_matches:
            try:
                numbers = [int(m) for m in years_matches if int(m) <= 40]
                if numbers:
                    max_years = max(numbers)
            except ValueError:
                pass

        # Check explicit seniority titles
        is_lead = bool(re.search(r"\b(staff engineer|principal engineer|tech lead|engineering manager|architect)\b", lower))
        is_senior = bool(re.search(r"\b(senior software engineer|senior developer|sr\. developer|senior engineer)\b", lower))
        is_junior = bool(re.search(r"\b(junior developer|jr\. developer|junior engineer|intern|associate engineer)\b", lower))

        if max_years >= 7 or is_lead:
            return "Lead / Expert"
        elif max_years >= 4 or is_senior:
            return "Senior"
        elif max_years >= 2 or (max_years == 0 and not is_junior and any(v in lower for v in self.ACTION_VERBS[:5])):
            return "Intermediate"
        elif max_years == 1 or is_junior:
            return "Junior"
        elif max_years == 0 and ("student" in lower or "freshman" in lower or "internship" in lower):
            return "Entry-Level"

        if max_years > 0:
            return "Intermediate"

        return "Unknown"

    def extract_education_keywords(self, text: str) -> List[str]:
        """
        Detect degrees and academic credentials in text.
        """
        if not text:
            return []
        found = set()
        for pattern, label in self.DEGREE_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                found.add(label)
        return sorted(list(found))

    def calculate_quality_score(
        self,
        text: str,
        skills: List[str],
        education: List[str],
        experience_level: str
    ) -> Tuple[int, Dict[str, int], List[str], List[str]]:
        """
        Compute an explainable resume quality score (0–100)
        and generate strengths and improvement areas.
        """
        if not text or len(text.strip()) == 0:
            return 0, {}, [], ["Upload a complete resume document to generate an analysis."]

        breakdown = {
            "skills": 0,
            "experience_and_projects": 0,
            "education": 0,
            "contact_details": 0,
            "structure_and_keywords": 0,
        }
        strengths: List[str] = []
        improvements: List[str] = []

        # 1. Skills Completeness (Max 30 pts)
        skill_count = len(skills)
        if skill_count >= 10:
            breakdown["skills"] = 30
            strengths.append(f"Strong skill breadth: {skill_count} technical competencies detected.")
        elif skill_count >= 6:
            breakdown["skills"] = 22
            strengths.append(f"Solid technical foundation with {skill_count} key skills.")
        elif skill_count >= 2:
            breakdown["skills"] = 14
            improvements.append("Add more technical proficiencies and tooling to your Skills section.")
        else:
            breakdown["skills"] = 5
            improvements.append("Clearly highlight core programming languages, frameworks, and databases.")

        # 2. Experience & Projects (Max 25 pts)
        lower = text.lower()
        action_verb_count = sum(1 for v in self.ACTION_VERBS if re.search(rf"\b{v}\b", lower))
        has_metrics = bool(re.search(r"\b(?:\d+%\s*|\$\d+|\d+\s*users|\d+\s*x)\b", lower))

        exp_pts = 0
        if action_verb_count >= 5:
            exp_pts += 15
        elif action_verb_count >= 2:
            exp_pts += 10
        else:
            exp_pts += 5

        if has_metrics:
            exp_pts += 10
            strengths.append("Demonstrates quantitative impact and metric-driven achievements.")
        else:
            improvements.append("Include quantitative metrics and measurable outcomes (e.g., % improvement, latency reduced).")

        breakdown["experience_and_projects"] = min(25, exp_pts)

        # 3. Education (Max 15 pts)
        if education:
            breakdown["education"] = 15
            strengths.append(f"Academic credentials clearly identified ({', '.join(education)}).")
        elif "university" in lower or "college" in lower or "degree" in lower or "gpa" in lower:
            breakdown["education"] = 10
        else:
            breakdown["education"] = 0
            improvements.append("Specify educational background, degrees, or current field of study.")

        # 4. Contact & Profiles (Max 10 pts)
        contact_pts = 0
        if self.EMAIL_PATTERN.search(text):
            contact_pts += 4
        if self.PHONE_PATTERN.search(text):
            contact_pts += 3
        if self.LINK_PATTERN.search(text):
            contact_pts += 3
            strengths.append("Professional profile or portfolio link included.")
        else:
            improvements.append("Add a link to your GitHub, portfolio, or LinkedIn profile.")

        breakdown["contact_details"] = min(10, contact_pts)

        # 5. Structure and Keyword Density (Max 20 pts)
        word_count = len(text.split())
        struct_pts = 0
        if word_count >= 250:
            struct_pts += 10
        elif word_count >= 100:
            struct_pts += 5

        # Check section headings
        has_sections = bool(re.search(r"\b(skills|experience|education|projects|summary)\b", lower))
        if has_sections:
            struct_pts += 10
        else:
            struct_pts += 5
            improvements.append("Organize your resume with distinct sections: Summary, Skills, Experience, Education.")

        breakdown["structure_and_keywords"] = min(20, struct_pts)

        total_score = sum(breakdown.values())
        total_score = max(0, min(100, total_score))

        return total_score, breakdown, strengths, improvements

    def analyze_resume_text(self, text: str) -> Dict[str, Any]:
        """
        Main analysis pipeline for resume text.
        Returns complete structured analysis.
        """
        clean_text = text_processor.clean_text(text)
        skills = skill_extractor.extract_skills(clean_text)
        categorized_skills = skill_extractor.categorize_skills(skills)
        education_keywords = self.extract_education_keywords(clean_text)
        experience_level = self.determine_experience_level(clean_text)

        score, breakdown, strengths, improvements = self.calculate_quality_score(
            clean_text, skills, education_keywords, experience_level
        )

        # Extract top technical keywords
        tokens = text_processor.tokenize(clean_text, remove_stopwords=True)
        tech_kw = [t for t in tokens if len(t) > 2 and t not in [s.lower() for s in skills]][:15]

        return {
            "skills": skills,
            "categorized_skills": categorized_skills,
            "experience_level": experience_level,
            "education_keywords": education_keywords,
            "technical_keywords": tech_kw,
            "strengths": strengths,
            "improvement_areas": improvements,
            "resume_quality_score": score,
            "quality_breakdown": breakdown,
            "word_count": len(clean_text.split()),
        }


resume_analyzer = ResumeAnalyzer()
