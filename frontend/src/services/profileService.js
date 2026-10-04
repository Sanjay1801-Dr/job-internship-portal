import apiClient from './api';

export const profileService = {
  // Core Profile
  getMyProfile: async () => {
    const response = await apiClient.get('/api/v1/profile/me');
    return response.data;
  },

  createProfile: async (data) => {
    const response = await apiClient.post('/api/v1/profile', data);
    return response.data;
  },

  updateProfile: async (data) => {
    const response = await apiClient.put('/api/v1/profile/me', data);
    return response.data;
  },

  deleteProfile: async () => {
    const response = await apiClient.delete('/api/v1/profile/me');
    return response.data;
  },

  getCompletion: async () => {
    const response = await apiClient.get('/api/v1/profile/me/completion');
    return response.data;
  },

  // Skills
  getSkills: async () => {
    const response = await apiClient.get('/api/v1/profile/me/skills');
    return response.data;
  },

  addSkill: async (skillData) => {
    const response = await apiClient.post('/api/v1/profile/me/skills', skillData);
    return response.data;
  },

  updateSkill: async (skillId, skillData) => {
    const response = await apiClient.put(`/api/v1/profile/me/skills/${skillId}`, skillData);
    return response.data;
  },

  deleteSkill: async (skillId) => {
    const response = await apiClient.delete(`/api/v1/profile/me/skills/${skillId}`);
    return response.data;
  },

  // Education
  getEducation: async () => {
    const response = await apiClient.get('/api/v1/profile/me/education');
    return response.data;
  },

  addEducation: async (eduData) => {
    const response = await apiClient.post('/api/v1/profile/me/education', eduData);
    return response.data;
  },

  updateEducation: async (id, eduData) => {
    const response = await apiClient.put(`/api/v1/profile/me/education/${id}`, eduData);
    return response.data;
  },

  deleteEducation: async (id) => {
    const response = await apiClient.delete(`/api/v1/profile/me/education/${id}`);
    return response.data;
  },

  // Work Experience
  getExperience: async () => {
    const response = await apiClient.get('/api/v1/profile/me/experience');
    return response.data;
  },

  addExperience: async (expData) => {
    const response = await apiClient.post('/api/v1/profile/me/experience', expData);
    return response.data;
  },

  updateExperience: async (id, expData) => {
    const response = await apiClient.put(`/api/v1/profile/me/experience/${id}`, expData);
    return response.data;
  },

  deleteExperience: async (id) => {
    const response = await apiClient.delete(`/api/v1/profile/me/experience/${id}`);
    return response.data;
  },

  // Projects
  getProjects: async () => {
    const response = await apiClient.get('/api/v1/profile/me/projects');
    return response.data;
  },

  addProject: async (projectData) => {
    const response = await apiClient.post('/api/v1/profile/me/projects', projectData);
    return response.data;
  },

  updateProject: async (id, projectData) => {
    const response = await apiClient.put(`/api/v1/profile/me/projects/${id}`, projectData);
    return response.data;
  },

  deleteProject: async (id) => {
    const response = await apiClient.delete(`/api/v1/profile/me/projects/${id}`);
    return response.data;
  },

  // Certifications
  getCertifications: async () => {
    const response = await apiClient.get('/api/v1/profile/me/certifications');
    return response.data;
  },

  addCertification: async (certData) => {
    const response = await apiClient.post('/api/v1/profile/me/certifications', certData);
    return response.data;
  },

  updateCertification: async (id, certData) => {
    const response = await apiClient.put(`/api/v1/profile/me/certifications/${id}`, certData);
    return response.data;
  },

  deleteCertification: async (id) => {
    const response = await apiClient.delete(`/api/v1/profile/me/certifications/${id}`);
    return response.data;
  },
};

export default profileService;
