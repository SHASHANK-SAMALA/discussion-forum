import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { createPost } from '../api/forum.api';
import PostEditor from '../components/posts/PostEditor';
import './CreatePostPage.css';

function CreatePostPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const resolveError = (requestError) => {
    const responseData = requestError?.response?.data;
    if (typeof responseData?.message === 'string' && responseData.message.trim()) {
      return responseData.message;
    }
    if (typeof responseData?.detail === 'string' && responseData.detail.trim()) {
      return responseData.detail;
    }
    if (Array.isArray(responseData?.detail) && responseData.detail.length) {
      const first = responseData.detail[0];
      if (first?.msg) {
        return first.msg;
      }
    }
    return 'Failed to create post';
  };

  const handleSubmit = async (payload) => {
    setLoading(true);
    setError('');
    try {
      const createdPost = await createPost(payload);
      navigate(`/posts/${createdPost.thread_id || createdPost.id}`);
    } catch (requestError) {
      setError(resolveError(requestError));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="create-post-page">
      <header className="create-post-head">
        <h1 className="create-post-title">Create a post</h1>
        <p className="create-post-subtitle">Share your question, idea, or update with the community.</p>
      </header>
      {error ? <p className="create-post-error">{error}</p> : null}
      <PostEditor onSubmit={handleSubmit} loading={loading} />
    </main>
  );
}

export default CreatePostPage;
