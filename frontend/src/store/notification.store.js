import { create } from 'zustand';

export const useNotificationStore = create((set) => ({
  notifications: [],
  unreadCount: 0,
  setNotifications: (notifications) =>
    set(() => {
      const seen = new Set();
      const unique = notifications.filter((item) => {
        if (!item?.id || seen.has(item.id)) {
          return false;
        }
        seen.add(item.id);
        return true;
      });
      return {
        notifications: unique,
        unreadCount: unique.filter((item) => !item.read).length,
      };
    }),
  addNotification: (notification) =>
    set((state) => {
      if (notification?.id && state.notifications.some((item) => item.id === notification.id)) {
        console.log('[🔔 STORE] Notification already exists:', notification.id);
        return state;
      }
      const next = [notification, ...state.notifications].slice(0, 50);
      console.log('[🔔 STORE] Added notification, total:', next.length, 'unread:', next.filter((item) => !item.read).length);
      return {
        notifications: next,
        unreadCount: next.filter((item) => !item.read).length,
      };
    }),
  markRead: (notificationId) =>
    set((state) => {
      const next = state.notifications.map((item) =>
        item.id === notificationId ? { ...item, read: true } : item
      );
      return {
        notifications: next,
        unreadCount: next.filter((item) => !item.read).length,
      };
    }),
  removeNotification: (notificationId) =>
    set((state) => {
      const next = state.notifications.filter((item) => item.id !== notificationId);
      return {
        notifications: next,
        unreadCount: next.filter((item) => !item.read).length,
      };
    }),
  markAllRead: () =>
    set((state) => ({
      notifications: state.notifications.map((item) => ({ ...item, read: true })),
      unreadCount: 0,
    })),
}));
