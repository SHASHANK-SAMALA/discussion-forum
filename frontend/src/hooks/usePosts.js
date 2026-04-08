import { useCallback, useEffect, useState } from 'react';

import { getPosts } from '../api/forum.api';

export function usePosts({ sort = 'latest', page = 1, perPage = 10 } = {}) {
  const [posts, setPosts] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const refreshPosts = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const result = await getPosts({ sort, page, per_page: perPage });
      setPosts(result?.items || []);
      setTotal(Number(result?.total || 0));
    } catch (requestError) {
      setError(requestError?.response?.data?.message || 'Failed to load posts');
    } finally {
      setLoading(false);
    }
  }, [sort, page, perPage]);

  useEffect(() => {
    refreshPosts();
  }, [refreshPosts]);

  return { posts, total, loading, error, refreshPosts };
}
