import api from './api';

// 1. Dashboard Statistics & Recent Activity
export const getDashboardStats = async () => {
  const response = await api.get('/api/v1/admin/dashboard/stats');
  return response.data;
};

export const getRecentActivity = async () => {
  const response = await api.get('/api/v1/admin/dashboard/recent-activity');
  return response.data;
};

// 2. User Management
export const getUsers = async (params = {}) => {
  const response = await api.get('/api/v1/admin/users', { params });
  return response.data;
};

export const getUser = async (userId) => {
  const response = await api.get(`/api/v1/admin/users/${userId}`);
  return response.data;
};

export const updateUserStatus = async (userId, isActive) => {
  const response = await api.patch(`/api/v1/admin/users/${userId}/status`, {
    is_active: isActive,
  });
  return response.data;
};

// 3. Company Management
export const getCompanies = async (params = {}) => {
  const response = await api.get('/api/v1/admin/companies', { params });
  return response.data;
};

export const getCompany = async (companyId) => {
  const response = await api.get(`/api/v1/admin/companies/${companyId}`);
  return response.data;
};

export const updateCompanyStatus = async (companyId, isActive) => {
  const response = await api.patch(`/api/v1/admin/companies/${companyId}/status`, {
    is_active: isActive,
  });
  return response.data;
};

// 4. Job Management & Moderation
export const getJobs = async (params = {}) => {
  const response = await api.get('/api/v1/admin/jobs', { params });
  return response.data;
};

export const getJob = async (jobId) => {
  const response = await api.get(`/api/v1/admin/jobs/${jobId}`);
  return response.data;
};

export const publishJob = async (jobId) => {
  const response = await api.patch(`/api/v1/admin/jobs/${jobId}/publish`);
  return response.data;
};

export const unpublishJob = async (jobId) => {
  const response = await api.patch(`/api/v1/admin/jobs/${jobId}/unpublish`);
  return response.data;
};

export const activateJob = async (jobId) => {
  const response = await api.patch(`/api/v1/admin/jobs/${jobId}/activate`);
  return response.data;
};

export const deactivateJob = async (jobId) => {
  const response = await api.patch(`/api/v1/admin/jobs/${jobId}/deactivate`);
  return response.data;
};

export const updateJobModeration = async (jobId, action) => {
  const response = await api.patch(`/api/v1/admin/jobs/${jobId}/${action}`);
  return response.data;
};

// 5. Internship Management & Moderation
export const getInternships = async (params = {}) => {
  const response = await api.get('/api/v1/admin/internships', { params });
  return response.data;
};

export const getInternship = async (internshipId) => {
  const response = await api.get(`/api/v1/admin/internships/${internshipId}`);
  return response.data;
};

export const publishInternship = async (internshipId) => {
  const response = await api.patch(`/api/v1/admin/internships/${internshipId}/publish`);
  return response.data;
};

export const unpublishInternship = async (internshipId) => {
  const response = await api.patch(`/api/v1/admin/internships/${internshipId}/unpublish`);
  return response.data;
};

export const activateInternship = async (internshipId) => {
  const response = await api.patch(`/api/v1/admin/internships/${internshipId}/activate`);
  return response.data;
};

export const deactivateInternship = async (internshipId) => {
  const response = await api.patch(`/api/v1/admin/internships/${internshipId}/deactivate`);
  return response.data;
};

export const updateInternshipModeration = async (internshipId, action) => {
  const response = await api.patch(`/api/v1/admin/internships/${internshipId}/${action}`);
  return response.data;
};

// 6. Global Application Monitoring
export const getApplications = async (params = {}) => {
  const response = await api.get('/api/v1/admin/applications', { params });
  return response.data;
};

export const getApplication = async (applicationId) => {
  const response = await api.get(`/api/v1/admin/applications/${applicationId}`);
  return response.data;
};

export const adminService = {
  getDashboardStats,
  getRecentActivity,
  getUsers,
  getUser,
  updateUserStatus,
  getCompanies,
  getCompany,
  updateCompanyStatus,
  getJobs,
  getJob,
  publishJob,
  unpublishJob,
  activateJob,
  deactivateJob,
  updateJobModeration,
  getInternships,
  getInternship,
  publishInternship,
  unpublishInternship,
  activateInternship,
  deactivateInternship,
  updateInternshipModeration,
  getApplications,
  getApplication,
};

export default adminService;
