import { useNavigate } from 'react-router-dom';

import { markNotificationRead } from '../../api/notification.api';
import { useNotificationStore } from '../../store/notification.store';
import './NotificationItem.css';

function IconWrapper({ children }) {
  return (
    <span className="notification-item-icon" aria-hidden="true">
      {children}
    </span>
  );
}

function NotificationTypeIcon({ kind }) {
  if (kind === 'upvote') {
    return (
      <IconWrapper>
        <svg viewBox="0 0 16 16" width="14" height="14">
          <path d="M8 3.2 11.7 7H9.5v5.4h-3V7H4.3L8 3.2z" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" />
        </svg>
      </IconWrapper>
    );
  }

  if (kind === 'mention') {
    return (
      <IconWrapper>
        <svg viewBox="0 0 16 16" width="14" height="14">
          <path d="M11.8 6.5a3.8 3.8 0 1 0-1.2 4.1" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
          <path d="M11.8 6.5V8a1.2 1.2 0 0 0 2.4 0V6.7" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      </IconWrapper>
    );
  }

  if (kind === 'reply' || kind === 'comment') {
    return (
      <IconWrapper>
        <svg viewBox="0 0 16 16" width="14" height="14">
          <path d="M3 3.5h10v6H8.5L6 12v-2.5H3z" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" />
        </svg>
      </IconWrapper>
    );
  }

  if (kind === 'post') {
    return (
      <IconWrapper>
        <svg viewBox="0 0 16 16" width="14" height="14">
          <rect x="3" y="3" width="10" height="10" rx="1.2" fill="none" stroke="currentColor" strokeWidth="1.4" />
          <path d="M5.3 6h5.4M5.3 8h5.4M5.3 10h3.8" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      </IconWrapper>
    );
  }

  return (
    <IconWrapper>
      <svg viewBox="0 0 16 16" width="14" height="14">
        <circle cx="8" cy="8" r="5" fill="none" stroke="currentColor" strokeWidth="1.4" />
      </svg>
    </IconWrapper>
  );
}

function NotificationItem({ item, onClick }) {
  const navigate = useNavigate();
  const removeNotification = useNotificationStore((state) => state.removeNotification);
  const createdAt = item?.created_at ? new Date(item.created_at).toLocaleString() : '';

  const markAsRead = async () => {
    try {
      await markNotificationRead(item.id);
    } finally {
      removeNotification(item.id);
    }
  };

  const handleClick = async () => {
    await markAsRead();
    const threadId = item?.payload?.thread_id || item?.thread_id;
    const postId = item?.post_id || item?.payload?.post_id;
    if (threadId || postId) {
      const targetUrl = `/posts/${threadId || postId}`;
      if (window.location.pathname === targetUrl) {
        window.dispatchEvent(new CustomEvent('forum_reload_post', { detail: { type: 'forum_reload_post' } }));
      } else {
        navigate(targetUrl);
      }
    }
    onClick?.();
  };

  return (
    <div className={`notification-item ${item.read ? '' : 'is-unread'}`}>
      <button type="button" className="notification-item-open" onClick={handleClick}>
        <NotificationTypeIcon kind={item.kind} />
        <div className="notification-item-content">
          <p className="notification-item-text">{item.message || 'Placeholder notification'}</p>
          {createdAt ? <span className="notification-item-time">{createdAt}</span> : null}
        </div>
      </button>
      <button type="button" className="notification-item-read" onClick={markAsRead}>
        Mark as read
      </button>
    </div>
  );
}

export default NotificationItem;
