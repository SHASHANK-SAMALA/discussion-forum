import { useNotificationStore } from '../../store/notification.store';
import { markAllNotificationsRead } from '../../api/notification.api';
import NotificationItem from './NotificationItem';
import './NotificationPanel.css';

function NotificationPanel({ onClose }) {
  const notifications = useNotificationStore((state) => state.notifications);
  const markAllRead = useNotificationStore((state) => state.markAllRead);

  const handleMarkAll = async () => {
    try {
      await markAllNotificationsRead();
    } finally {
      markAllRead();
      onClose?.();
    }
  };

  return (
    <div className="notification-panel">
      <div className="notification-panel-head">
        <strong>Notifications</strong>
        {notifications.length ? (
          <button type="button" className="notification-mark-all" onClick={handleMarkAll}>
            Mark all read
          </button>
        ) : null}
      </div>
      <div className="notification-panel-list">
        {notifications.length ? (
          notifications.map((item) => <NotificationItem key={item.id} item={item} onClick={onClose} />)
        ) : (
          <div className="notification-empty">
            <span className="notification-empty-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="18" height="18">
                <path
                  d="M7 9a5 5 0 0 1 10 0v4l1.5 2.2H5.5L7 13V9z"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
                <path d="M10.5 19a1.5 1.5 0 0 0 3 0" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
              </svg>
            </span>
            <p>No notifications yet.</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default NotificationPanel;
