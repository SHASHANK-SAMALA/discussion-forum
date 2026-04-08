import client from './client';
import { useAuthStore } from '../store/auth.store';

function authQuery() {
  const token = useAuthStore.getState().accessToken;
  return token ? { params: { token } } : undefined;
}

export async function getNotifications() {
  const response = await client.get('/notifications', authQuery());
  return response.data;
}

export async function markAllNotificationsRead() {
  const response = await client.post('/notifications/mark-all-read', null, authQuery());
  return response.data;
}

export async function markNotificationRead(notificationId) {
  const response = await client.post('/notifications/mark-read', { notification_id: notificationId }, authQuery());
  return response.data;
}
