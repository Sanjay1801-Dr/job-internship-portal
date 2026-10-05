import api from './api';

/**
 * AI Service for NLP-based resume analysis, opportunity matching,
 * skill gap discovery, and personalized recommendations.
 */

export const getAIStatus = async () => {
  const response = await api.get('/api/v1/ai/status');
  return response.data;
};

export const analyzeResume = async (resumeId) => {
  const response = await api.post(`/api/v1/ai/resumes/${resumeId}/analyze`);
  return response.data;
};

export const matchJob = async (jobId, resumeId = null) => {
  const params = resumeId ? { resume_id: resumeId } : {};
  const response = await api.get(`/api/v1/ai/match/jobs/${jobId}`, { params });
  return response.data;
};

export const matchInternship = async (internshipId, resumeId = null) => {
  const params = resumeId ? { resume_id: resumeId } : {};
  const response = await api.get(`/api/v1/ai/match/internships/${internshipId}`, { params });
  return response.data;
};

export const getJobSkillGap = async (jobId, resumeId = null) => {
  const params = resumeId ? { resume_id: resumeId } : {};
  const response = await api.get(`/api/v1/ai/skill-gap/jobs/${jobId}`, { params });
  return response.data;
};

export const getInternshipSkillGap = async (internshipId, resumeId = null) => {
  const params = resumeId ? { resume_id: resumeId } : {};
  const response = await api.get(`/api/v1/ai/skill-gap/internships/${internshipId}`, { params });
  return response.data;
};

export const getJobRecommendations = async (limit = 10) => {
  const response = await api.get('/api/v1/ai/recommendations/jobs', {
    params: { limit },
  });
  return response.data;
};

export const getInternshipRecommendations = async (limit = 10) => {
  const response = await api.get('/api/v1/ai/recommendations/internships', {
    params: { limit },
  });
  return response.data;
};

export const aiService = {
  getAIStatus,
  analyzeResume,
  matchJob,
  matchInternship,
  getJobSkillGap,
  getInternshipSkillGap,
  getJobRecommendations,
  getInternshipRecommendations,
};

export default aiService;
