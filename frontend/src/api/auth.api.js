import client from './client';

export async function register(payload) {
  const response = await client.post('/auth/register', payload);
  return response.data;
}

export async function login(payload) {
  const response = await client.post('/auth/login', payload);
  return response.data;
}

export async function me() {
  const response = await client.get('/auth/me');
  return response.data;
}

export async function refresh() {
  const response = await client.post('/auth/refresh');
  return response.data;
}

export async function logout() {
  const response = await client.post('/auth/logout');
  return response.data;
}

export async function updateProfile(payload) {
  const response = await client.patch('/auth/me', payload);
  return response.data;
}

export async function changePassword(payload) {
  const response = await client.post('/auth/change-password', payload);
  return response.data;
}

export async function suggestUsers(params = {}) {
  const response = await client.get('/auth/users/suggest', { params });
  return response.data;
}

export async function deleteAccount(payload) {
  const response = await client.delete('/auth/me', { data: payload });
  return response.data;
}

export async function getAdminUsers(params = {}) {
  const response = await client.get('/auth/users', { params });
  return response.data;
}

export async function updateUserRole(userId, payload) {
  const response = await client.patch(`/auth/users/${userId}/role`, payload);
  return response.data;
}

export async function getUserProfileByUsername(username) {
  const response = await client.get('/auth/users/lookup', { params: { username } });
  return response.data;
}

export async function getUsersBatch(ids = []) {
  if (!ids.length) return [];
  const response = await client.get('/auth/users/batch', { params: { ids: ids.join(',') } });
  return response.data;
}
