"""
AI & NLP package for Full-Stack Job & Internship Portal.
Provides explainable NLP-based skill extraction, resume analysis,
weighted job matching, skill-gap analysis, and recommendation engines.
"""
from app.ai.text_processor import text_processor
from app.ai.skill_extractor import skill_extractor
from app.ai.resume_parser import resume_parser
from app.ai.resume_analyzer import resume_analyzer
from app.ai.job_matcher import job_matcher
from app.ai.recommender import recommender

__all__ = [
    "text_processor",
    "skill_extractor",
    "resume_parser",
    "resume_analyzer",
    "job_matcher",
    "recommender",
]
