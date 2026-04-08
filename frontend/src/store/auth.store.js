import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  accessToken: null,
  isLoggedIn: false,
  isInitializing: true,
  loginSuccess: (token, user) =>
    set({
      accessToken: token,
      user,
      isLoggedIn: true,
      isInitializing: false,
    }),
  logout: () =>
    set({
      user: null,
      accessToken: null,
      isLoggedIn: false,
      isInitializing: false,
    }),
  setUser: (user) => set((state) => ({ ...state, user })),
  setToken: (token) => set((state) => ({ ...state, accessToken: token, isLoggedIn: Boolean(token) })),
  setInitializing: (value) => set((state) => ({ ...state, isInitializing: value })),
}));
