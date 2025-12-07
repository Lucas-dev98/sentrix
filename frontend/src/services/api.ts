import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  // Health Check
  getHealth: () => api.get('/health'),
  getStatus: () => api.get('/status'),

  // Instagram Influencers
  getInfluencerData: (username: string) => 
    api.get(`/api/instagram/influencer/${username}/real-data`),
  
  validateToken: (token: string) =>
    api.post('/api/instagram/validate-token', { token }),

  // Posts & Comments Scraping
  scrapePostsComments: (data: { account_url: string; max_posts?: number }) =>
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
