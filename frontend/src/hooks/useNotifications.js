import { useNotificationStore } from '../store/notification.store';

export function useNotifications() {
  const notifications = useNotificationStore((state) => state.notifications);
  const unreadCount = useNotificationStore((state) => state.unreadCount);

  return { notifications, unreadCount };
}
