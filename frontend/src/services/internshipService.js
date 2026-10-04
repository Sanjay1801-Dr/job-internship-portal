import apiClient from './api';

export const internshipService = {
  // Public listing with optional query filters and pagination
  listInternships: async (params = {}) => {
    const response = await apiClient.get('/api/v1/internships', { params });
    return response.data;
  },

  // Public/recruiter internship details by ID
  getInternshipById: async (internshipId) => {
    const response = await apiClient.get(`/api/v1/internships/${internshipId}`);
    return response.data;
  },

  // Recruiter: list all cohorts belonging to the recruiter's company
  getMyCompanyInternships: async (params = {}) => {
    const response = await apiClient.get('/api/v1/internships/my-company', { params });
    return response.data;
  },

  // Recruiter/Admin: create a new internship cohort
  createInternship: async (internshipData) => {
    const response = await apiClient.post('/api/v1/internships', internshipData);
    return response.data;
  },

  // Recruiter/Admin: update internship details
  updateInternship: async (internshipId, internshipData) => {
    const response = await apiClient.put(`/api/v1/internships/${internshipId}`, internshipData);
    return response.data;
  },

  // Recruiter/Admin: publish draft internship
  publishInternship: async (internshipId) => {
    const response = await apiClient.post(`/api/v1/internships/${internshipId}/publish`);
    return response.data;
  },

  // Recruiter/Admin: unpublish internship to draft
  unpublishInternship: async (internshipId) => {
    const response = await apiClient.post(`/api/v1/internships/${internshipId}/unpublish`);
    return response.data;
  },

  // Recruiter/Admin: activate internship
  activateInternship: async (internshipId) => {
    const response = await apiClient.post(`/api/v1/internships/${internshipId}/activate`);
    return response.data;
  },

  // Recruiter/Admin: deactivate internship
  deactivateInternship: async (internshipId) => {
    const response = await apiClient.post(`/api/v1/internships/${internshipId}/deactivate`);
    return response.data;
  },

  // Recruiter/Admin: delete internship
  deleteInternship: async (internshipId) => {
    const response = await apiClient.delete(`/api/v1/internships/${internshipId}`);
    return response.data;
  },
};

export default internshipService;
