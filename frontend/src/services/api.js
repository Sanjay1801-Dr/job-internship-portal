import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Phase 2: Attach auth tokens here
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const errorDetails = {
      message: error.response?.data?.detail || error.message || 'An unexpected error occurred',
      status: error.response?.status,
    };
    return Promise.reject(errorDetails);
  }
);

export const apiService = {
  // Service health and status
  getRoot: async () => {
    const response = await apiClient.get('/');
    return response.data;
  },
  getHealth: async () => {
    const response = await apiClient.get('/api/health');
    return response.data;
  },
};

export default apiClient;
