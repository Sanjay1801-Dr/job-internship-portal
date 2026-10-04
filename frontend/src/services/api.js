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
    // Attach JWT access token if present in localStorage
    const token = localStorage.getItem('access_token');
    if (token && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }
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
    // Handle 401 Unauthorized responses without infinite redirects
    if (error.response?.status === 401) {
      // Discard stale token on authentication failure
      localStorage.removeItem('access_token');
      localStorage.removeItem('portal_user');
    }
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
