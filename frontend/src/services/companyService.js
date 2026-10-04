import apiClient from './api';

export const companyService = {
  // Public company listing with query filters & pagination
  listCompanies: async (params = {}) => {
    const response = await apiClient.get('/api/v1/companies', { params });
    return response.data;
  },

  // Public company profile details by ID
  getCompanyById: async (companyId) => {
    const response = await apiClient.get(`/api/v1/companies/${companyId}`);
    return response.data;
  },

  // Recruiter: get currently affiliated company profile
  getMyCompany: async () => {
    const response = await apiClient.get('/api/v1/companies/me');
    return response.data;
  },

  // Recruiter: get company summary dashboard stats (completion + jobs + internships count)
  getMyCompanySummary: async () => {
    const response = await apiClient.get('/api/v1/companies/me/summary');
    return response.data;
  },

  // Recruiter: get profile completion percentage and checklist
  getMyCompanyCompletion: async () => {
    const response = await apiClient.get('/api/v1/companies/me/completion');
    return response.data;
  },

  // Recruiter/Admin: register a new company (auto-links recruiter)
  createCompany: async (companyData) => {
    const response = await apiClient.post('/api/v1/companies', companyData);
    return response.data;
  },

  // Recruiter: update affiliated company profile
  updateMyCompany: async (companyData) => {
    const response = await apiClient.put('/api/v1/companies/me', companyData);
    return response.data;
  },

  // Admin/Recruiter: update company by ID
  updateCompany: async (companyId, companyData) => {
    const response = await apiClient.put(`/api/v1/companies/${companyId}`, companyData);
    return response.data;
  },
};

export default companyService;
