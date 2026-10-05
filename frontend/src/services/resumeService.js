import api from './api';

export const resumeService = {
  /**
   * Upload a new candidate resume (multipart/form-data).
   * @param {FormData} formData - Contains 'file' and optional 'set_default'.
   */
  uploadResume: async (formData) => {
    const response = await api.post('/api/v1/resumes', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Fetch all resumes belonging to the currently authenticated jobseeker.
   */
  getMyResumes: async () => {
    const response = await api.get('/api/v1/resumes/me');
    return response.data;
  },

  /**
   * Fetch metadata for a specific resume.
   * @param {number|string} resumeId
   */
  getResume: async (resumeId) => {
    const response = await api.get(`/api/v1/resumes/${resumeId}`);
    return response.data;
  },

  /**
   * Download candidate's own resume via authenticated Blob stream.
   * @param {number|string} resumeId
   * @param {string} filename - Display filename for save prompt
   */
  downloadResume: async (resumeId, filename = 'resume.pdf') => {
    const response = await api.get(`/api/v1/resumes/${resumeId}/download`, {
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

  /**
   * Mark a resume as the candidate's default resume.
   * @param {number|string} resumeId
   */
  setDefaultResume: async (resumeId) => {
    const response = await api.patch(`/api/v1/resumes/${resumeId}/default`);
    return response.data;
  },

  /**
   * Replace the physical file of an existing resume.
   * @param {number|string} resumeId
   * @param {FormData} formData - Contains replacement 'file'
   */
  replaceResume: async (resumeId, formData) => {
    const response = await api.put(`/api/v1/resumes/${resumeId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Delete a resume record and associated stored file.
   * @param {number|string} resumeId
   */
  deleteResume: async (resumeId) => {
    const response = await api.delete(`/api/v1/resumes/${resumeId}`);
    return response.data;
  },
};

export default resumeService;
