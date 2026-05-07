import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' }
});

// Auth interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Auth
export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
};

// Dashboard
export const dashboardAPI = {
  getSummary: () => api.get('/dashboard/summary'),
};

// Pipelines
export const pipelinesAPI = {
  list: () => api.get('/pipelines'),
  get: (id) => api.get(`/pipelines/${id}`),
  getRuns: (id, limit = 50) => api.get(`/pipelines/${id}/runs?limit=${limit}`),
};

// Metrics
export const metricsAPI = {
  getQuality: (pipelineId) => api.get(`/metrics/quality${pipelineId ? `?pipeline_id=${pipelineId}` : ''}`),
  getHealth: () => api.get('/metrics/health'),
};

// Anomalies
export const anomaliesAPI = {
  list: (params = {}) => api.get('/anomalies', { params }),
  getHeatmap: () => api.get('/anomalies/heatmap'),
};

// Alerts
export const alertsAPI = {
  list: (params = {}) => api.get('/alerts', { params }),
  acknowledge: (id) => api.post(`/alerts/${id}/acknowledge`),
};

// AI Insights
export const insightsAPI = {
  list: (params = {}) => api.get('/insights', { params }),
};

// Predictions
export const predictionsAPI = {
  list: () => api.get('/predictions'),
};

// Simulation
export const simulateAPI = {
  ingest: () => api.post('/simulate/ingest'),
};

export default api;
