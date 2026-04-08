import { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';

import { deletePost, getPostById, updatePost, vote } from '../api/forum.api';
import PostDetail from '../components/posts/PostDetail';
import { useComments } from '../hooks/useComments';
import { useUiStore } from '../store/ui.store';
import './PostPage.css';

function PostPage() {
  const navigate = useNavigate();
  const { threadId } = useParams();
  const addToast = useUiStore((state) => state.addToast);
  const [post, setPost] = useState(null);
  const [error, setError] = useState('');
  const [isPostVotePending, setIsPostVotePending] = useState(false);
  const [commentVotePending, setCommentVotePending] = useState({});
  const { comments, addComment, loadComments, updateCommentById, deleteCommentById } = useComments(threadId);

  const loadPost = useCallback(async () => {
    try {
      const response = await getPostById(threadId);
      setPost(response);
    } catch (requestError) {
      setError(requestError?.response?.data?.message || 'Failed to load post');
    }
  }, [threadId]);

  useEffect(() => {
    void loadPost();
  }, [loadPost]);

  useEffect(() => {
    const handler = (event) => {
      const payload = event?.detail;
      if (!payload || !threadId) return;

      if (payload.type === 'forum_reload_post') {
        void loadComments();
        void loadPost();
        return;
      }

      const payloadThreadId = payload?.data?.thread_id;
      const payloadPostId = payload?.data?.post_id ? String(payload.data.post_id) : null;
      const currentPostId = post?.id ? String(post.id) : null;
      const match = payloadThreadId === threadId || payloadThreadId === currentPostId || payloadPostId === currentPostId;

      if (payload.type === 'new_comment' && match) {
        void loadComments();
        void loadPost();
        return;
      }
      if ((payload.type === 'post_updated' || payload.type === 'post_deleted') && match) {
        void loadPost();
        return;
      }
      if ((payload.type === 'comment_updated' || payload.type === 'comment_deleted') && match) {
        void loadComments();
        void loadPost();
        return;
      }
      if (payload.type === 'vote_update') {
        const { target_type } = payload?.data || {};
        if (target_type === 'post' && match) {
          void loadPost();
        }
        if (target_type === 'comment' && match) {
          void loadComments();
        }
      }
    };
    window.addEventListener('forum_event', handler);
    window.addEventListener('forum_reload_post', handler);
    return () => {
      window.removeEventListener('forum_event', handler);
      window.removeEventListener('forum_reload_post', handler);
    };
  }, [threadId, loadComments, loadPost, post?.id]);

  useEffect(() => {
    if (!threadId) return undefined;

    // Fallback sync: keeps post/comments fresh even if WS events are delayed.
    const refresh = () => {
      void loadComments();
      void loadPost();
    };

    const intervalId = window.setInterval(refresh, 3000);
    const onFocus = () => refresh();
    const onVisibility = () => {
      if (document.visibilityState === 'visible') {
        refresh();
      }
    };

    window.addEventListener('focus', onFocus);
    document.addEventListener('visibilitychange', onVisibility);

    return () => {
      window.clearInterval(intervalId);
      window.removeEventListener('focus', onFocus);
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [threadId, loadComments, loadPost]);

  const handleVote = async (value) => {
    if (!post?.id || isPostVotePending) return;
    setIsPostVotePending(true);
    try {
      const res = await vote({ target_type: 'post', target_id: Number(post.id), value });
      if (res?.action === 'unchanged') {
        addToast({ type: 'info', message: 'You already voted on this post.' });
        return;
      }
      const response = await getPostById(threadId);
      setPost(response);
    } finally {
      setIsPostVotePending(false);
    }
  };

  const handleCommentVote = async (commentId, value) => {
    if (!commentId || commentVotePending[commentId]) return;
    setCommentVotePending((prev) => ({ ...prev, [commentId]: true }));
    try {
      const res = await vote({ target_type: 'comment', target_id: commentId, value });
      if (res?.action === 'unchanged' && value === 1) {
        addToast({ type: 'info', message: 'You have upvoted this comment already.' });
        return;
      }
      await loadComments();
    } finally {
      setCommentVotePending((prev) => {
        const next = { ...prev };
        delete next[commentId];
        return next;
      });
    }
  };

  const handlePostEdit = async (data) => {
    if (!post?.id) return;
    try {
      const updatedPost = await updatePost(post.thread_id || post.id, data);
      setPost(updatedPost);
      addToast({ type: 'success', message: 'Post updated successfully' });
    } catch (err) {
      addToast({ type: 'error', message: err?.response?.data?.message || 'Failed to update post' });
    }
  };

  const handlePostDelete = async () => {
    if (!post?.thread_id && !post?.id) return;
    const confirmed = window.confirm('Delete this post?');
    if (!confirmed) return;
    await deletePost(post.thread_id || post.id);
    navigate('/');
  };

  if (error) {
    return (
      <main className="post-page">
        <p className="post-page-error">{error}</p>
      </main>
    );
  }

  return (
    <main className="post-page">
      <PostDetail
        post={post}
        comments={comments}
        onSubmitComment={addComment}
        onVote={handleVote}
        onCommentVote={handleCommentVote}
        onCommentEdit={updateCommentById}
        onCommentDelete={deleteCommentById}
        onDeletePost={handlePostDelete}
        onEditPost={handlePostEdit}
      />
    </main>
  );
}

export default PostPage;
