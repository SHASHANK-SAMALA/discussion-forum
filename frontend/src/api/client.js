import axios from 'axios';

import { useAuthStore } from '../store/auth.store';

const client = axios.create({
  baseURL: '/',
  withCredentials: true,
});

client.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let pendingRequests = [];

const processQueue = (token, error) => {
  pendingRequests.forEach(({ resolve, reject, request }) => {
    if (token) {
      request.headers = request.headers || {};
      request.headers.Authorization = `Bearer ${token}`;
      resolve(client(request));
      return;
    }

    reject(error);
  });
  pendingRequests = [];
};

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    const status = error?.response?.status;

    if (status === 401 && !originalRequest?.url?.includes('/auth/refresh') && !originalRequest?._retry) {
      originalRequest._retry = true;

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingRequests.push({ resolve, reject, request: originalRequest });
        });
      }

      isRefreshing = true;

      try {
        const refreshResponse = await axios.post('/auth/refresh', {}, { withCredentials: true });
        const token = refreshResponse.data.access_token;
        useAuthStore.getState().setToken(token);
        processQueue(token, null);
        originalRequest.headers.Authorization = `Bearer ${token}`;
        return client(originalRequest);
      } catch (refreshError) {
        processQueue(null, refreshError);
        useAuthStore.getState().logout();
        if (!window.location.pathname.startsWith('/login')) {
          window.location.href = '/login';
        }
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default client;
