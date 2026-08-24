"use client";
import { create } from "zustand";
import { api } from "@/lib/api";
import { saveAuth, clearAuth, getStoredUser } from "@/lib/auth";
import type { User } from "@/lib/types";

interface AuthStore {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  register: (name: string, email: string, password: string) => Promise<void>;
  initialize: () => void;
}

export const useAuth = create<AuthStore>((set, get) => ({
  user: null,
  loading: false,

  login: async (email: string, password: string) => {
    set({ loading: true });
    try {
      const token = await api.login(email, password);
      saveAuth(token.access_token, token.refresh_token, token.user);
      set({ user: token.user, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  logout: () => {
    clearAuth();
    set({ user: null });
    window.location.href = "/";
  },

  register: async (name: string, email: string, password: string) => {
    set({ loading: true });
    try {
      const user = await api.register(name, email, password);
      // Auto-login after register
      await get().login(email, password);
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  initialize: () => {
    const user = getStoredUser();
    set({ user });
  },
}));