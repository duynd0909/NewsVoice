/**
 * API client for NewsVoice mobile app
 */
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_URL = __DEV__ 
  ? 'http://localhost:8000' // Change to your backend URL
  : 'https://api.newsvoice.com'; // Production URL

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      await AsyncStorage.removeItem('access_token');
      // Navigate to login (handled by navigation)
    }
    return Promise.reject(error);
  }
);

export interface User {
  id: number;
  name: string;
  email: string;
}

export interface Source {
  id: number;
  name: string;
  url: string;
  rss_link?: string;
  language: string;
  is_active: boolean;
  is_default: boolean;
}

export interface Article {
  id: number;
  title: string;
  url: string;
  summary?: string;
  full_text?: string;
  topic?: string;
  published_at?: string;
  source_id: number;
  keywords: string[];
  categories: string[];
}

export interface AudioFile {
  id: number;
  article_id: number;
  tts_url: string;
  voice: string;
  voice_gender?: string;
  language: string;
  duration?: number;
  file_size?: number;
}

// Auth API
export const authAPI = {
  register: async (name: string, email: string, password: string) => {
    const response = await api.post('/api/v1/auth/register', { name, email, password });
    return response.data;
  },
  login: async (email: string, password: string) => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    const response = await api.post('/api/v1/auth/token', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },
  getMe: async () => {
    const response = await api.get('/api/v1/auth/me');
    return response.data;
  },
};

// Sources API
export const sourcesAPI = {
  getAll: async () => {
    const response = await api.get('/api/v1/sources/');
    return response.data;
  },
  create: async (source: Omit<Source, 'id' | 'is_active' | 'is_default'>) => {
    const response = await api.post('/api/v1/sources/', source);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/api/v1/sources/${id}`);
  },
};

// Articles API
export const articlesAPI = {
  getAll: async (params?: { skip?: number; limit?: number; topic?: string; source_id?: number }) => {
    const response = await api.get('/api/v1/articles/', { params });
    return response.data;
  },
  getFeed: async (params?: { skip?: number; limit?: number }) => {
    const response = await api.get('/api/v1/articles/feed', { params });
    return response.data;
  },
  getById: async (id: number) => {
    const response = await api.get(`/api/v1/articles/${id}`);
    return response.data;
  },
  getTopics: async () => {
    const response = await api.get('/api/v1/articles/topics/list');
    return response.data;
  },
};

// Audio API
export const audioAPI = {
  getArticleAudio: async (articleId: number) => {
    const response = await api.get(`/api/v1/audio/article/${articleId}`);
    return response.data;
  },
  generateAudio: async (articleId: number, voice?: string, summarize?: boolean) => {
    const response = await api.post('/api/v1/audio/generate', {
      article_id: articleId,
      voice: voice || 'alloy',
      summarize: summarize ?? true,
    });
    return response.data;
  },
};

// User API
export const userAPI = {
  getPreferences: async () => {
    const response = await api.get('/api/v1/user/preferences');
    return response.data;
  },
  updatePreferences: async (preferences: any, subscriptions: number[]) => {
    const response = await api.put('/api/v1/user/preferences', {
      preferences,
      subscriptions,
    });
    return response.data;
  },
  getHistory: async (params?: { skip?: number; limit?: number }) => {
    const response = await api.get('/api/v1/user/history', { params });
    return response.data;
  },
  updateProgress: async (articleId: number, progress: number) => {
    const response = await api.post(`/api/v1/user/history/${articleId}/progress`, null, {
      params: { progress },
    });
    return response.data;
  },
  toggleLike: async (articleId: number, liked: boolean) => {
    const response = await api.post(`/api/v1/user/history/${articleId}/like`, null, {
      params: { liked },
    });
    return response.data;
  },
};

export default api;

