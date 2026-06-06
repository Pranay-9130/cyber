import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const isAuthRequest = error.config?.url?.includes('/auth/login')
      || error.config?.url?.includes('/auth/register');

    if (error.response?.status === 401 && !isAuthRequest) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
      }
    }

    if (!error.response) {
      error.userMessage = 'Cannot reach the server. Start the backend with: python run.py';
    } else if (error.response.data?.error) {
      error.userMessage = error.response.data.error;
    }

    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  profile: () => api.get('/auth/profile'),
};

export const phishingAPI = {
  check: (url) => api.post('/phishing/check', { url }),
  history: (page = 1) => api.get(`/phishing/history?page=${page}`),
};

export const scanAPI = {
  scanEmail: (content) => api.post('/scan/email', { content }),
  scanMessage: (content) => api.post('/scan/message', { content }),
  scanUrl: (url) => api.post('/scan/url', { url }),
  batchScan: (type, items) => api.post('/scan/batch', { type, items }),
  health: () => api.get('/scan/health'),
};

export const dashboardAPI = {
  stats: () => api.get('/dashboard/stats'),
  charts: () => api.get('/dashboard/charts'),
};

export const alertsAPI = {
  getAll: (params) => api.get('/alerts', { params }),
  update: (id, data) => api.put(`/alerts/${id}`, data),
};

export const adminAPI = {
  users: () => api.get('/admin/users'),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  blockUser: (id, blocked) => api.put(`/admin/users/${id}/block`, { blocked }),
  scans: (page = 1) => api.get(`/admin/scans?page=${page}`),
  alerts: () => api.get('/admin/alerts'),
  stats: () => api.get('/admin/stats'),
  generateReport: () => api.get('/admin/reports/generate', { responseType: 'blob' }),
};

export default api;
