import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/users/login', { username: email, password }),
  
  register: (userData: {
    email: string;
    password: string;
    full_name: string;
    phone?: string;
  }) => api.post('/users/', userData),
  
  getMe: () => api.get('/users/me'),
  
  updateMe: (userData: any) => api.put('/users/me', userData),
};

// Portfolio API
export const portfolioAPI = {
  getPortfolios: () => api.get('/portfolio/'),
  
  getPortfolio: (id: number) => api.get(`/portfolio/${id}`),
  
  createPortfolio: (portfolioData: any) =>
    api.post('/portfolio/', portfolioData),
  
  getPortfolioHoldings: (id: number) =>
    api.get(`/portfolio/${id}/holdings`),
  
  addHolding: (portfolioId: number, holdingData: any) =>
    api.post(`/portfolio/${portfolioId}/holdings`, holdingData),
  
  getPortfolioAnalytics: (id: number) =>
    api.get(`/portfolio/${id}/analytics`),
  
  getPortfolioForecast: (id: number, days?: number) =>
    api.get(`/portfolio/${id}/forecast`, { params: { days } }),
};

// Transactions API
export const transactionsAPI = {
  getTransactions: (params?: {
    skip?: number;
    limit?: number;
    start_date?: string;
    end_date?: string;
  }) => api.get('/transactions/', { params }),
  
  getAnomalousTransactions: () => api.get('/transactions/anomalies'),
  
  analyzeTransactions: () => api.post('/transactions/analyze'),
  
  getTransactionStatistics: (days?: number) =>
    api.get('/transactions/statistics', { params: { days } }),
  
  getSpendingPatterns: () => api.get('/transactions/spending-patterns'),
  
  flagTransaction: (transactionId: number, reason: string) =>
    api.post(`/transactions/${transactionId}/flag`, { reason }),
};

// News API
export const newsAPI = {
  getNews: (params?: {
    skip?: number;
    limit?: number;
    category?: string;
    source?: string;
  }) => api.get('/news/', { params }),
  
  ingestNews: () => api.post('/news/ingest'),
  
  getNewsArticle: (id: number) => api.get(`/news/${id}`),
  
  analyzeNews: (id: number) => api.post(`/news/analyze/${id}`),
  
  getMarketSentiment: (days?: number) =>
    api.get('/news/sentiment/market', { params: { days } }),
  
  getTrendingRiskTopics: () => api.get('/news/trending/risk-topics'),
};

// Users API
export const usersAPI = {
  getPreferences: () => api.get('/users/preferences'),
  
  updatePreferences: (preferences: any) =>
    api.put('/users/preferences', preferences),
};

// Dashboard API
export const dashboardAPI = {
  getOverview: () => api.get('/dashboard/overview'),
  
  getRiskSummary: () => api.get('/dashboard/risk-summary'),
  
  getDailyBriefing: (date?: string) =>
    api.get('/dashboard/daily-briefing', { params: { date } }),
};

export default api;