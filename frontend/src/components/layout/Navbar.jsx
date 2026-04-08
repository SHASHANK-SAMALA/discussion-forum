import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';

import { logout as logoutApi } from '../../api/auth.api';
import { ROLES } from '../../utils/constants';
import { useAuthStore } from '../../store/auth.store';
import { useUiStore } from '../../store/ui.store';
import Avatar from '../ui/Avatar';
import Badge from '../ui/Badge';
import Button from '../ui/Button';
import NotificationBell from '../notifications/NotificationBell';
import SearchBar from '../search/SearchBar';
import './Navbar.css';

/* ── Icons ──────────────────────────────────────────────── */
function SunIcon() {
  return (
    <svg viewBox="0 0 24 24" className="theme-icon" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="5" /><line x1="12" y1="1" x2="12" y2="3" /><line x1="12" y1="21" x2="12" y2="23" /><line x1="4.22" y1="4.22" x2="5.64" y2="5.64" /><line x1="18.36" y1="18.36" x2="19.78" y2="19.78" /><line x1="1" y1="12" x2="3" y2="12" /><line x1="21" y1="12" x2="23" y2="12" /><line x1="4.22" y1="19.78" x2="5.64" y2="18.36" /><line x1="18.36" y1="5.64" x2="19.78" y2="4.22" />
    </svg>
  );
}

function MoonIcon() {
  return (
    <svg viewBox="0 0 24 24" className="theme-icon" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z" />
    </svg>
  );
}

function PlusIcon() {
  return (
    <svg viewBox="0 0 24 24" className="navbar-create-icon" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
    </svg>
  );
}

function NewIcon() {
  return (
    <svg viewBox="0 0 20 20" className="navbar-tab-icon" fill="currentColor"><path d="M10 2a1 1 0 011 1v6h6a1 1 0 110 2h-6v6a1 1 0 11-2 0v-6H3a1 1 0 110-2h6V3a1 1 0 011-1z" /></svg>
  );
}

function FireIcon() {
  return (
    <svg viewBox="0 0 20 20" className="navbar-tab-icon" fill="currentColor"><path fillRule="evenodd" d="M12.395 2.553a1 1 0 00-1.45-.385c-.345.23-.614.558-.822.88-.214.33-.403.713-.57 1.116-.334.804-.614 1.768-.84 2.734a31.365 31.365 0 00-.613 3.58 2.64 2.64 0 01-.945-1.067c-.328-.68-.398-1.534-.398-2.654A1 1 0 005.05 6.05 6.981 6.981 0 003 11a7 7 0 1011.95-4.95c-.592-.591-.98-.985-1.348-1.467-.363-.476-.724-1.063-1.207-2.03zM12.12 15.12A3 3 0 017 13s.879.5 2.5.5c0-1 .5-4 1.25-4.5.5 1 .786 1.293 1.371 1.879A2.99 2.99 0 0113 13a2.99 2.99 0 01-.879 2.121z" clipRule="evenodd" /></svg>
  );
}

function TrendingIcon() {
  return (
    <svg viewBox="0 0 20 20" className="navbar-tab-icon" fill="currentColor"><path fillRule="evenodd" d="M12 7a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0V8.414l-4.293 4.293a1 1 0 01-1.414 0L8 10.414l-4.293 4.293a1 1 0 01-1.414-1.414l5-5a1 1 0 011.414 0L11 10.586 14.586 7H12z" clipRule="evenodd" /></svg>
  );
}

function TopIcon() {
  return (
    <svg viewBox="0 0 20 20" className="navbar-tab-icon" fill="currentColor"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" /></svg>
  );
}

function getDashboardPath(role) {
  if (role === ROLES.ADMIN) return '/dashboard/admin';
  if (role === ROLES.MODERATOR) return '/dashboard/moderator';
  return '/dashboard/member';
}

function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const user = useAuthStore((state) => state.user);
  const isLoggedIn = useAuthStore((state) => state.isLoggedIn);
  const logoutStore = useAuthStore((state) => state.logout);
  const theme = useUiStore((state) => state.theme);
  const toggleTheme = useUiStore((state) => state.toggleTheme);
  const addToast = useUiStore((state) => state.addToast);
  const [open, setOpen] = useState(false);
  const avatarMenuRef = useRef(null);
  const isAuthPage = location.pathname === '/login' || location.pathname === '/register';

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (avatarMenuRef.current && !avatarMenuRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    if (open) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [open]);

  const dashboardPath = useMemo(() => getDashboardPath(user?.role), [user?.role]);

  const handleSearch = (query) => {
    const trimmed = (query || '').trim();
    if (!trimmed) {
      navigate('/search');
      return;
    }
    navigate(`/search?q=${encodeURIComponent(trimmed)}`);
  };

  const handleLogout = async () => {
    try {
      await logoutApi();
    } catch {
      // ignore network errors during logout cleanup
    }
    logoutStore();
    setOpen(false);
    addToast({ type: 'info', message: 'Logged out successfully.' });
    navigate('/');
  };

  return (
    <header className="navbar">
      <div className="navbar-top">
        <Link to="/" className="navbar-logo">
          <span className="navbar-logo-icon">T</span>
          <span>ThreadHub</span>
        </Link>

        <div className="navbar-center">
          <SearchBar onSearch={handleSearch} />
        </div>

        <div className="navbar-right">
          {isLoggedIn ? (
            <Link className="navbar-create-btn" to="/posts/create">
              <PlusIcon />
              <span>Create</span>
            </Link>
          ) : null}

          <button className="theme-toggle" onClick={toggleTheme} aria-label="Toggle theme">
            {theme === 'dark' ? <MoonIcon /> : <SunIcon />}
          </button>

          {isLoggedIn ? <NotificationBell /> : null}

          {isLoggedIn ? (
            <div className="avatar-menu-wrap" ref={avatarMenuRef}>
              <button className="avatar-trigger" onClick={() => setOpen((v) => !v)}>
                <Avatar name={user?.username} src={user?.avatar_url} size="lg" />
              </button>
              {open ? (
                <div className="avatar-menu">
                  <div className="avatar-menu-head">
                    <strong>{user?.username}</strong>
                    <Badge role={user?.role} />
                  </div>
                  <Link className="avatar-link" to="/profile" onClick={() => setOpen(false)}>
                    Profile
                  </Link>
                  <Link className="avatar-link" to={dashboardPath} onClick={() => setOpen(false)}>
                    Dashboard
                  </Link>
                  <div className="avatar-divider" />
                  <Button variant="danger" size="sm" onClick={handleLogout}>
                    Log Out
                  </Button>
                </div>
              ) : null}
            </div>
          ) : (
            <div className="auth-actions">
              <Link to="/login">
                <Button variant="ghost" size="sm">Log In</Button>
              </Link>
              <Link to="/register">
                <Button size="sm">Sign Up</Button>
              </Link>
            </div>
          )}
        </div>
      </div>

      {!isAuthPage ? (
        <nav className="navbar-tabs" aria-label="Feed tabs">
          <NavLink className="navbar-tab" to="/?sort=latest" end>
            <NewIcon /> New
          </NavLink>
          <NavLink className="navbar-tab" to="/?sort=popular">
            <FireIcon /> Hot
          </NavLink>
          <NavLink className="navbar-tab" to="/?sort=trending">
            <TrendingIcon /> Rising
          </NavLink>
          <NavLink className="navbar-tab" to="/?sort=top">
            <TopIcon /> Top
          </NavLink>
        </nav>
      ) : null}
    </header>
  );
}

export default Navbar;
