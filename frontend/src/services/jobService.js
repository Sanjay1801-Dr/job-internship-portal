import apiClient from './api';

export const jobService = {
  // Public listing with optional query filters and pagination
  listJobs: async (params = {}) => {
    const response = await apiClient.get('/api/v1/jobs', { params });
    return response.data;
  },

  // Public/recruiter job details by ID
  getJobById: async (jobId) => {
    const response = await apiClient.get(`/api/v1/jobs/${jobId}`);
    return response.data;
  },

  // Recruiter: list all postings belonging to the recruiter's company
  getMyCompanyJobs: async (params = {}) => {
    const response = await apiClient.get('/api/v1/jobs/my-company', { params });
    return response.data;
  },

  // Recruiter/Admin: create a new job posting
  createJob: async (jobData) => {
    const response = await apiClient.post('/api/v1/jobs', jobData);
    return response.data;
  },

  // Recruiter/Admin: update job details
  updateJob: async (jobId, jobData) => {
    const response = await apiClient.put(`/api/v1/jobs/${jobId}`, jobData);
    return response.data;
  },

  // Recruiter/Admin: publish draft job
  publishJob: async (jobId) => {
    const response = await apiClient.post(`/api/v1/jobs/${jobId}/publish`);
    return response.data;
  },

  // Recruiter/Admin: unpublish job to draft
  unpublishJob: async (jobId) => {
    const response = await apiClient.post(`/api/v1/jobs/${jobId}/unpublish`);
    return response.data;
  },

  // Recruiter/Admin: activate/reopen job
  activateJob: async (jobId) => {
    const response = await apiClient.post(`/api/v1/jobs/${jobId}/activate`);
    return response.data;
  },

  // Recruiter/Admin: deactivate/close job
  deactivateJob: async (jobId) => {
    const response = await apiClient.post(`/api/v1/jobs/${jobId}/deactivate`);
    return response.data;
  },

  // Recruiter/Admin: delete job
  deleteJob: async (jobId) => {
    const response = await apiClient.delete(`/api/v1/jobs/${jobId}`);
    return response.data;
  },
};

export default jobService;
