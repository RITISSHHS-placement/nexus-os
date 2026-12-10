import { create } from 'zustand';
import type { User } from '../types';
import { auth as authApi } from '../services/api';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (email: string, username: string, password: string) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('nexus_token'),
  isLoading: false,

  login: async (username, password) => {
    set({ isLoading: true });
    try {
      const data = await authApi.login(username, password);
      localStorage.setItem('nexus_token', data.access_token);
      set({ user: data.user, token: data.access_token, isLoading: false });
    } catch (e) {
      set({ isLoading: false });
      throw e;
    }
  },

  register: async (email, username, password) => {
    set({ isLoading: true });
    try {
      const data = await authApi.register({ email, username, password });
      localStorage.setItem('nexus_token', data.access_token);
      set({ user: data.user, token: data.access_token, isLoading: false });
    } catch (e) {
      set({ isLoading: false });
      throw e;
    }
  },

  logout: () => {
    localStorage.removeItem('nexus_token');
    set({ user: null, token: null });
  },

  loadUser: async () => {
    try {
      const user = await authApi.me();
      set({ user });
    } catch {
      set({ user: null, token: null });
      localStorage.removeItem('nexus_token');
    }
  },
}));
