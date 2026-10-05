import api from './api';

export const applicationService = {
  /**
   * Submit an application for a published, active job.
   */
  applyToJob: async (jobId, payload) => {
    const response = await api.post(`/api/v1/applications/jobs/${jobId}`, payload);
    return response.data;
  },

  /**
   * Submit an application for a published, active internship.
   */
  applyToInternship: async (internshipId, payload) => {
    const response = await api.post(`/api/v1/applications/internships/${internshipId}`, payload);
    return response.data;
  },

  /**
   * Retrieve paginated applications submitted by current jobseeker.
   */
  getMyApplications: async (params = {}) => {
    const response = await api.get('/api/v1/applications/me', { params });
    return response.data;
  },

  /**
   * Check if current jobseeker has already applied to a specific job or internship.
   */
  checkApplication: async (params = {}) => {
    const response = await api.get('/api/v1/applications/check', { params });
    return response.data;
  },

  /**
   * Retrieve full details of an application (authorized for candidate owner, company recruiter, or admin).
   */
  getApplication: async (applicationId) => {
    const response = await api.get(`/api/v1/applications/${applicationId}`);
    return response.data;
  },

  /**
   * Allow candidate to withdraw their own active application with an optional reason.
   */
  withdrawApplication: async (applicationId, reason = null) => {
    const payload = reason ? { reason } : {};
    const response = await api.post(`/api/v1/applications/${applicationId}/withdraw`, payload);
    return response.data;
  },

  /**
   * Retrieve append-only status change audit history for an application.
   */
  getApplicationHistory: async (applicationId) => {
    const response = await api.get(`/api/v1/applications/${applicationId}/history`);
    return response.data;
  },

  /**
   * Retrieve company applications for recruiters/admins.
   */
  getCompanyApplications: async (params = {}) => {
    const response = await api.get('/api/v1/applications/company', { params });
    return response.data;
  },

  /**
   * Update application review status with an optional comment (recruiter/admin only).
   */
  updateApplicationStatus: async (applicationId, status, comment = null) => {
    const payload = { status };
    if (comment && comment.trim()) {
      payload.comment = comment.trim();
    }
    const response = await api.patch(`/api/v1/applications/${applicationId}/status`, payload);
    return response.data;
  },

  /**
   * Download resume attached to an application (authorized for applicant, posting company recruiter, or admin).
   * @param {number|string} applicationId
   * @param {string} filename - Display filename for save prompt
   */
  downloadApplicationResume: async (applicationId, filename = 'application_resume.pdf') => {
    const response = await api.get(`/api/v1/applications/${applicationId}/resume`, {
      responseType: 'blob',
    });

    const blob = new Blob([response.data], {
      type: response.headers['content-type'] || 'application/pdf',
    });
    const downloadUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.parentNode.removeChild(link);
    window.URL.revokeObjectURL(downloadUrl);
    return true;
  },
};

export default applicationService;
