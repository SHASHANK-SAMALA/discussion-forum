import { create } from 'zustand';

const applyTheme = (theme) => {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem('theme', theme);
};

export const useUiStore = create((set, get) => ({
  loading: false,
  toasts: [],
  theme: localStorage.getItem('theme') || 'dark',
  setLoading: (loading) => set({ loading }),
  addToast: (toast) => {
    const id = `toast-${Date.now()}-${Math.random().toString(16).slice(2)}`;
    const next = [...get().toasts, { id, type: 'info', ...toast }];
    set({ toasts: next.slice(-3) });
  },
  removeToast: (id) => set({ toasts: get().toasts.filter((toast) => toast.id !== id) }),
  toggleTheme: () => {
    const next = get().theme === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    set({ theme: next });
  },
  setTheme: (theme) => {
    applyTheme(theme);
    set({ theme });
  },
}));
