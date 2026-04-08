import { useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';

import PostList from '../components/posts/PostList';
import Pagination from '../components/ui/Pagination';
import { usePosts } from '../hooks/usePosts';
import { useAuthStore } from '../store/auth.store';
import './HomePage.css';

function HomePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const isLoggedIn = useAuthStore((state) => state.isLoggedIn);
  const sort = searchParams.get('sort') || 'latest';
  const page = Math.max(Number(searchParams.get('page') || '1'), 1);
  const perPage = 10;
  const { posts, total, loading, error, refreshPosts } = usePosts({ sort, page, perPage });
  const totalPages = Math.max(1, Math.ceil(total / perPage));

  const handlePageChange = (nextPage) => {
    const safePage = Math.min(Math.max(nextPage, 1), totalPages);
    const next = new URLSearchParams(searchParams);
    if (safePage <= 1) {
      next.delete('page');
    } else {
      next.set('page', String(safePage));
    }
    setSearchParams(next);
  };

  // lightweight realtime: refresh feed on new-post/vote updates
  useEffect(() => {
    const handler = (event) => {
      const payload = event?.detail;
      if (!payload) return;
      if (
        payload.type === 'new_post' ||
        payload.type === 'vote_update' ||
        payload.type === 'new_comment' ||
        payload.type === 'comment_updated' ||
        payload.type === 'comment_deleted' ||
        payload.type === 'post_updated' ||
        payload.type === 'post_deleted'
      ) {
        void refreshPosts?.();
      }
    };
    window.addEventListener('forum_event', handler);
    return () => window.removeEventListener('forum_event', handler);
  }, [refreshPosts]);

  return (
    <div className="home-layout">
      {/* ── Main Feed ── */}
      <div className="home-feed">
        {error ? <p className="home-error">{error}</p> : null}
        <PostList posts={posts} loading={loading} />
        <Pagination page={page} totalPages={totalPages} onPageChange={handlePageChange} />
      </div>

      {/* ── Sidebar ── */}
      <aside className="home-sidebar">
        <div className="sidebar-card">
          <div className="sidebar-card-head">
            <h3>About ThreadHub</h3>
          </div>
          <p className="sidebar-card-text">
            A real-time discussion forum for sharing ideas, asking questions, and engaging with the community.
          </p>
          {isLoggedIn ? (
            <Link to="/posts/create" className="sidebar-create-btn">
              Create Post
            </Link>
          ) : (
            <Link to="/register" className="sidebar-create-btn">
              Join the Community
            </Link>
          )}
        </div>

        <div className="sidebar-card">
          <div className="sidebar-card-head">
            <h3>Forum Rules</h3>
          </div>
          <ol className="sidebar-rules">
            <li>Be respectful to other members</li>
            <li>No spam or self-promotion</li>
            <li>Use descriptive titles</li>
            <li>Stay on topic</li>
            <li>Report rule violations</li>
          </ol>
        </div>
      </aside>
    </div>
  );
}

export default HomePage;
