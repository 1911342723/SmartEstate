/**
 * 认证状态管理 (Zustand)。
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface AuthState {
  token: string | null;
  userId: string | null;
  username: string | null;
  role: string | null;
  isAuthenticated: boolean;
  login: (data: { access_token: string; user_id: string; username: string; role: string }) => void;
  logout: () => void;
  setUsername: (name: string) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      userId: null,
      username: null,
      role: null,
      isAuthenticated: false,

      login: (data) =>
        set({
          token: data.access_token,
          userId: data.user_id,
          username: data.username,
          role: data.role,
          isAuthenticated: true,
        }),

      logout: () =>
        set({
          token: null,
          userId: null,
          username: null,
          role: null,
          isAuthenticated: false,
        }),

      setUsername: (name) => set({ username: name }),
    }),
    { name: 'smart-estate-auth' },
  ),
);
