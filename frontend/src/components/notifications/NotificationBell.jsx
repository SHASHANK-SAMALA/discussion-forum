import { useEffect, useState, useRef } from 'react';
import { getNotifications } from '../../api/notification.api';
import { useNotificationStore } from '../../store/notification.store';
import NotificationPanel from './NotificationPanel';
import './NotificationBell.css';

function BellIcon() {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <path
        d="M6 9a6 6 0 1 1 12 0v4.2l1.4 2.2c.3.5 0 1.1-.6 1.1H5.2c-.6 0-.9-.6-.6-1.1L6 13.2V9z"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path d="M10 19a2 2 0 0 0 4 0" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

function NotificationBell() {
  const [open, setOpen] = useState(false);
  const bellRef = useRef(null);
  const unreadCount = useNotificationStore((state) => state.unreadCount);
  const setNotifications = useNotificationStore((state) => state.setNotifications);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (bellRef.current && !bellRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    if (open) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [open]);

  useEffect(() => {
    const load = async () => {
      try {
        const response = await getNotifications();
        const items = response?.items || [];
        console.log('[🔔 LOAD] Loaded notifications:', items.length, 'items');
        setNotifications(items);
      } catch (error) {
        console.log('[🔔 LOAD] Error loading notifications:', error);
        // ignore; realtime may still fill it
      }
    };
    load();

    const interval = window.setInterval(() => {
      void load();
    }, 8000);

    return () => {
      window.clearInterval(interval);
    };
  }, [setNotifications]);

  return (
    <div className="notification-bell-wrap" ref={bellRef}>
      <button
        type="button"
        className={`notification-bell ${open ? 'is-open' : ''}`}
        onClick={() => setOpen((value) => !value)}
        aria-label="Open notifications"
      >
        <span className="notification-bell-icon" aria-hidden="true">
          <BellIcon />
        </span>
        {unreadCount > 0 ? <span className="notification-badge">{unreadCount}</span> : null}
      </button>
      {open ? <NotificationPanel onClose={() => setOpen(false)} /> : null}
    </div>
  );
}

export default NotificationBell;
