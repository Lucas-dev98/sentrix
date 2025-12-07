import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user_email');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

export const apiService = {
  // Health Check
  getHealth: () => api.get('/health'),
  getStatus: () => api.get('/status'),

  // Generic HTTP methods
  get: <T = unknown>(url: string) => api.get<T>(url),
  post: <T = unknown>(url: string, data?: unknown) => api.post<T>(url, data),
  put: <T = unknown>(url: string, data?: unknown) => api.put<T>(url, data),
  delete: <T = unknown>(url: string) => api.delete<T>(url),

  // Instagram Influencers
  getInfluencerData: (username: string) => 
    api.get(`/api/instagram/influencer/${username}/real-data`),
  
  validateToken: (token: string) =>
    api.post('/api/instagram/validate-token', { token }),

  // Posts & Comments Scraping
  scrapePostsComments: (data: { username: string; posts_limit?: number }) =>
    api.post('/api/instagram/scrape-posts-comments', data),

  // Sync operations
  syncInfluencer: (userId: string) =>
    api.post(`/api/instagram/sync/${userId}`),

  syncBatch: (userIds: string[]) =>
    api.post('/api/instagram/sync-batch', { user_ids: userIds }),

  // Analytics
  getInfluencerSyncStatus: (username: string) =>
    api.get(`/api/instagram/influencer/${username}/sync-status`),

  searchMultiple: (usernames: string[]) =>
    api.post('/api/instagram/search-multiple', { usernames }),
};

export default api;
