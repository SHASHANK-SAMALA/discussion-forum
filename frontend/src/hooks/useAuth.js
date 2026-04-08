import { useAuthStore } from '../store/auth.store';

export function useAuth() {
  const user = useAuthStore((state) => state.user);
  const isLoggedIn = useAuthStore((state) => state.isLoggedIn);
  const isInitializing = useAuthStore((state) => state.isInitializing);

  return { user, isLoggedIn, isInitializing };
}
