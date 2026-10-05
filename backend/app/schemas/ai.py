from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class AIStatusResponse(BaseModel):
    """Status and capability descriptor for the AI engine."""
    ai_enabled: bool = True
    version: str = "1.0.0"
    nlp_engine: str = "NLP + TF-IDF + Cosine Similarity"
    features: List[str] = [
        "resume_parsing",
        "skill_extraction",
        "resume_quality_scoring",
        "opportunity_matching",
        "skill_gap_analysis",
        "personalized_recommendations"
    ]


class ResumeAnalysisResponse(BaseModel):
    """Structured response from AI resume analysis."""
    resume_id: int
    original_filename: str
    skills: List[str] = Field(default_factory=list)
    categorized_skills: Dict[str, List[str]] = Field(default_factory=dict)
    experience_level: str = "Unknown"
    education_keywords: List[str] = Field(default_factory=list)
    technical_keywords: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    improvement_areas: List[str] = Field(default_factory=list)
    resume_quality_score: int = Field(ge=0, le=100)
    quality_breakdown: Dict[str, int] = Field(default_factory=dict)
    word_count: int = 0


class MatchResponse(BaseModel):
    """Explainable opportunity matching response."""
    match_score: int = Field(ge=0, le=100)
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    matching_reasons: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    score_breakdown: Dict[str, int] = Field(default_factory=dict)
    target_type: str = "JOB"  # "JOB" or "INTERNSHIP"
    target_id: int
    target_title: str


class SkillGapResponse(BaseModel):
    """Skill gap analysis response."""
    target_type: str = "JOB"
    target_id: int
    target_title: str
    current_skills: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    suggested_learning_areas: List[str] = Field(default_factory=list)
    match_percentage: int = Field(ge=0, le=100)


class JobRecommendationItem(BaseModel):
    """Individual job recommendation with AI match score."""
    job_id: int
    title: str
    company_id: int
    company_name: str
    location: str
    employment_type: str
    experience_level: str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    match_score: int
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    matching_reasons: List[str] = Field(default_factory=list)


class JobRecommendationResponse(BaseModel):
    """Ranked list of job recommendations."""
    items: List[JobRecommendationItem]
    total: int


class InternshipRecommendationItem(BaseModel):
    """Individual internship recommendation with AI match score."""
    internship_id: int
    title: str
    company_id: int
    company_name: str
    location: str
    duration: str
    stipend: Optional[str] = None
    stipend_min: Optional[float] = None
    stipend_max: Optional[float] = None
    match_score: int
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    matching_reasons: List[str] = Field(default_factory=list)


class InternshipRecommendationResponse(BaseModel):
    """Ranked list of internship recommendations."""
    items: List[InternshipRecommendationItem]
    total: int
