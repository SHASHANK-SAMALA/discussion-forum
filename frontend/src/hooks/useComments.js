import { useCallback, useEffect, useMemo, useState } from 'react';

import { createComment, deleteComment, getComments, updateComment } from '../api/forum.api';

export function useComments(postId) {
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadComments = useCallback(async () => {
    if (!postId) {
      setComments([]);
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await getComments(postId);
      setComments(response?.items || []);
    } catch (requestError) {
      setError(requestError?.response?.data?.message || 'Failed to load comments');
    } finally {
      setLoading(false);
    }
  }, [postId]);

  useEffect(() => {
    loadComments();
  }, [loadComments]);

  const addComment = useCallback(
    async (content, parent_id = null) => {
      if (!postId) {
        return;
      }

      await createComment(postId, { content, parent_id });
      await loadComments();
    },
    [loadComments, postId]
  );

  const updateCommentById = useCallback(
    async (commentId, content) => {
      await updateComment(commentId, { content });
      await loadComments();
    },
    [loadComments]
  );

  const deleteCommentById = useCallback(
    async (commentId) => {
      await deleteComment(commentId);
      await loadComments();
    },
    [loadComments]
  );

  const totalComments = useMemo(() => comments.length, [comments]);
  return {
    comments,
    totalComments,
    loading,
    error,
    loadComments,
    addComment,
    updateCommentById,
    deleteCommentById,
  };
}
