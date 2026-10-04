import apiClient from './api';

const TOKEN_KEY = 'access_token';
const USER_KEY = 'portal_user';

export const authService = {
  /**
   * Authenticate user with credentials and store access token.
   * Note: In production environments, sensitive tokens can be stored in HttpOnly cookies.
   */
  login: async (email, password) => {
    const response = await apiClient.post('/api/v1/auth/login', {
      email,
      password,
    });
    const { access_token, user } = response.data;
    if (access_token) {
      localStorage.setItem(TOKEN_KEY, access_token);
    }
    if (user) {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
    }
    return response.data;
  },

  /**
   * Register a new user profile foundation (JOB_SEEKER or RECRUITER).
   */
  register: async (userData) => {
    const response = await apiClient.post('/api/v1/auth/register', userData);
    return response.data;
  },

  /**
   * Fetch currently authenticated user profile using Bearer JWT.
   */
  getCurrentUser: async () => {
    const response = await apiClient.get('/api/v1/auth/me');
    if (response.data) {
      localStorage.setItem(USER_KEY, JSON.stringify(response.data));
    }
    return response.data;
  },

  /**
   * Invalidate local session and inform the server.
   */
  logout: async () => {
    try {
      await apiClient.post('/api/v1/auth/logout');
    } catch {
      // Stateless JWT logout is primarily client-side removal
    } finally {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
    }
  },

  /**
   * Access token storage helpers
   */
  getToken: () => {
    return localStorage.getItem(TOKEN_KEY);
  },

  setToken: (token) => {
    if (token) {
      localStorage.setItem(TOKEN_KEY, token);
    } else {
      localStorage.removeItem(TOKEN_KEY);
    }
  },

  removeToken: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },

  getUser: () => {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    try {
      return JSON.parse(raw);
    } catch {
      return null;
    }
  },

  setUser: (user) => {
    if (user) {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
    } else {
      localStorage.removeItem(USER_KEY);
    }
  },
};

export default authService;
