import { useCallback, useEffect, useRef } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';

import { me, refresh } from './api/auth.api';
import ProtectedRoute from './components/auth/ProtectedRoute';
import Navbar from './components/layout/Navbar';
import Toast from './components/ui/Toast';
import { useSocket } from './socket/useSocket';
import { useAuthStore } from './store/auth.store';
import { useNotificationStore } from './store/notification.store';
import { useUiStore } from './store/ui.store';
import { ROLES } from './utils/constants';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import PostPage from './pages/PostPage';
import CreatePostPage from './pages/CreatePostPage';
import SearchPage from './pages/SearchPage';
import ProfilePage from './pages/ProfilePage';
import PublicProfilePage from './pages/PublicProfilePage';
import AdminDashboard from './pages/dashboards/AdminDashboard';
import ModeratorDashboard from './pages/dashboards/ModeratorDashboard';
import MemberDashboard from './pages/dashboards/MemberDashboard';
import './App.css';

function PublicOnlyRoute({ children }) {
  const isLoggedIn = useAuthStore((state) => state.isLoggedIn);
  if (isLoggedIn) {
    return <Navigate to="/" replace />;
  }
  return children;
}

function App() {
  const location = useLocation();
  const accessToken = useAuthStore((state) => state.accessToken);
  const loginSuccess = useAuthStore((state) => state.loginSuccess);
  const setToken = useAuthStore((state) => state.setToken);
  const setUser = useAuthStore((state) => state.setUser);
  const logout = useAuthStore((state) => state.logout);
  const setInitializing = useAuthStore((state) => state.setInitializing);
  const theme = useUiStore((state) => state.theme);
  const isAuthPage = location.pathname === '/login' || location.pathname === '/register';
  const hasBootstrappedAuth = useRef(false);
  const addNotification = useNotificationStore((state) => state.addNotification);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  useEffect(() => {
    const initializeAuth = async () => {
      if (hasBootstrappedAuth.current) {
        return;
      }
      hasBootstrappedAuth.current = true;

      setInitializing(true);

      if (isAuthPage) {
        setInitializing(false);
        return;
      }

      if (accessToken) {
        setInitializing(false);
        return;
      }

      try {
        const tokenResponse = await refresh();
        setToken(tokenResponse.access_token);
        const user = await me();
        setUser(user);
        loginSuccess(tokenResponse.access_token, user);
      } catch {
        logout();
      } finally {
        setInitializing(false);
      }
    };

    initializeAuth();
  }, [accessToken, isAuthPage, loginSuccess, logout, setInitializing, setToken, setUser]);

  // Stabilise the WS message handler so it doesn't cause reconnects on every render
  const handleSocketMessage = useCallback(
    (message) => {
      if (!message || typeof message !== 'object') {
        console.log('[WS] Received non-JSON message:', message);
        return;
      }
      
      console.log('[WS] Message received:', message.type, message);
      
      if (message.type === 'notification' && message.data) {
        console.log('[🔔 NOTIFICATION] Added to store:', message.data);
        addNotification(message.data);
        return;
      }
      
      if (
        message.type === 'new_post' ||
        message.type === 'new_comment' ||
        message.type === 'comment_updated' ||
        message.type === 'comment_deleted' ||
        message.type === 'vote_update' ||
        message.type === 'post_updated' ||
        message.type === 'post_deleted'
      ) {
        console.log('[📢 FORUM EVENT] Dispatching:', message.type);
        window.dispatchEvent(new CustomEvent('forum_event', { detail: message }));
      }
    },
    [addNotification]
  );

  useSocket(handleSocketMessage, accessToken);

  return (
    <div className="app-shell">
      <Navbar />
      <Toast />

      <main className="app-main">
        <Routes>
          <Route path="/" element={<HomePage />} />

          <Route
            path="/login"
            element={
              <PublicOnlyRoute>
                <LoginPage />
              </PublicOnlyRoute>
            }
          />

          <Route
            path="/register"
            element={
              <PublicOnlyRoute>
                <RegisterPage />
              </PublicOnlyRoute>
            }
          />

          <Route path="/posts/:threadId" element={<PostPage />} />

          <Route
            path="/posts/create"
            element={
              <ProtectedRoute>
                <CreatePostPage />
              </ProtectedRoute>
            }
          />

          <Route path="/search" element={<SearchPage />} />

          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            }
          />

          <Route path="/user/:username" element={<PublicProfilePage />} />

          <Route
            path="/dashboard/admin"
            element={
              <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/dashboard/moderator"
            element={
              <ProtectedRoute allowedRoles={[ROLES.ADMIN, ROLES.MODERATOR]}>
                <ModeratorDashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/dashboard/member"
            element={
              <ProtectedRoute>
                <MemberDashboard />
              </ProtectedRoute>
            }
          />
        </Routes>
      </main>
    </div>
  );
}

export default App;
