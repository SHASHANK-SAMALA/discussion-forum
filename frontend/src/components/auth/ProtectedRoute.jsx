import { Navigate, useLocation } from 'react-router-dom';

import Spinner from '../ui/Spinner';
import { useAuthStore } from '../../store/auth.store';

function ProtectedRoute({ children, allowedRoles }) {
  const isInitializing = useAuthStore((state) => state.isInitializing);
  const isLoggedIn = useAuthStore((state) => state.isLoggedIn);
  const user = useAuthStore((state) => state.user);
  const location = useLocation();

  if (isInitializing) {
    return (
      <div className="page-loading">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!isLoggedIn) {
    const returnPath = `${location.pathname}${location.search}`;
    return <Navigate to={`/login?return=${encodeURIComponent(returnPath)}`} replace />;
  }

  if (allowedRoles?.length && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default ProtectedRoute;
