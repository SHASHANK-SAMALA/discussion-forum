import client from './client';

export async function getPosts({ page = 1, per_page = 10, sort = 'latest' } = {}) {
  const response = await client.get('/forum/posts', { params: { page, per_page, sort } });
  return response.data;
}

export async function getPostById(postId) {
  const response = await client.get(`/forum/posts/${postId}`);
  return response.data;
}

export async function createPost(payload) {
  const response = await client.post('/forum/posts', payload);
  return response.data;
}

export async function updatePost(postId, payload) {
  const response = await client.put(`/forum/posts/${postId}`, payload);
  return response.data;
}

export async function deletePost(postId) {
  await client.delete(`/forum/posts/${postId}`);
}

export async function getComments(postId) {
  const response = await client.get(`/forum/comments/post/${postId}`);
  return response.data;
}

export async function createComment(postId, payload) {
  const response = await client.post(`/forum/posts/${postId}/comments`, payload);
  return response.data;
}

export async function updateComment(commentId, payload) {
  const response = await client.put(`/forum/comments/${commentId}`, payload);
  return response.data;
}

export async function deleteComment(commentId) {
  await client.delete(`/forum/comments/${commentId}`);
}

export async function vote(payload) {
  const response = await client.post('/forum/votes', payload);
  return response.data;
}

export async function searchPosts(params = {}) {
  const response = await client.get('/forum/search', { params });
  return response.data;
}

export async function getUserPosts(username, { page = 1, per_page = 10 } = {}) {
  const response = await client.get(`/forum/posts/user/${username}`, { params: { page, per_page } });
  return response.data;
}

export async function uploadMedia(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await client.post('/media/upload', formData);
  return response.data;
}

export async function getUpvoters(targetType, targetId) {
  const response = await client.get(`/forum/votes/${targetType}/${targetId}/upvoters`);
  return response.data;
}
