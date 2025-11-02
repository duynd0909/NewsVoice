import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { User, authAPI } from '../services/api';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isLoading: true,
  isAuthenticated: false,

  login: async (email: string, password: string) => {
    try {
      const response = await authAPI.login(email, password);
      await AsyncStorage.setItem('access_token', response.access_token);
      const user = await authAPI.getMe();
      set({ token: response.access_token, user, isAuthenticated: true });
    } catch (error) {
      throw error;
    }
  },

  register: async (name: string, email: string, password: string) => {
    try {
      await authAPI.register(name, email, password);
      const response = await authAPI.login(email, password);
      await AsyncStorage.setItem('access_token', response.access_token);
      const user = await authAPI.getMe();
      set({ token: response.access_token, user, isAuthenticated: true });
    } catch (error) {
      throw error;
    }
  },

  logout: async () => {
    await AsyncStorage.removeItem('access_token');
    set({ user: null, token: null, isAuthenticated: false });
  },

  loadUser: async () => {
    try {
      const token = await AsyncStorage.getItem('access_token');
      if (token) {
        const user = await authAPI.getMe();
        set({ token, user, isAuthenticated: true });
      }
    } catch (error) {
      await AsyncStorage.removeItem('access_token');
      set({ user: null, token: null, isAuthenticated: false });
    } finally {
      set({ isLoading: false });
    }
  },
}));

