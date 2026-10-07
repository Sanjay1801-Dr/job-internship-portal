import apiClient from './api';

export const notificationService = {
  // Fetch paginated notifications with optional unread and type filters
  getNotifications: async ({ page = 1, pageSize = 20, unreadOnly = false, type = null } = {}) => {
    const params = new URLSearchParams();
    params.append('page', page);
    params.append('page_size', pageSize);
    if (unreadOnly) {
      params.append('unread_only', 'true');
    }
    if (type) {
      params.append('type', type);
    }
    const response = await apiClient.get(`/api/v1/notifications?${params.toString()}`);
    return response.data;
  },

  // Get current unread notification count
  getUnreadCount: async () => {
    const response = await apiClient.get('/api/v1/notifications/unread-count');
    return response.data;
  },

  // Get single notification by ID
  getNotification: async (id) => {
    const response = await apiClient.get(`/api/v1/notifications/${id}`);
    return response.data;
  },

  // Mark single notification as read
  markAsRead: async (id) => {
    const response = await apiClient.patch(`/api/v1/notifications/${id}/read`);
    return response.data;
  },

  // Mark all unread notifications as read
  markAllAsRead: async () => {
    const response = await apiClient.post('/api/v1/notifications/mark-all-read');
    return response.data;
  },

  // Get user notification preferences
  getPreferences: async () => {
    const response = await apiClient.get('/api/v1/notification-preferences');
    return response.data;
  },

  // Update user notification preferences
  updatePreferences: async (payload) => {
    const response = await apiClient.put('/api/v1/notification-preferences', payload);
    return response.data;
  },
};

export default notificationService;
