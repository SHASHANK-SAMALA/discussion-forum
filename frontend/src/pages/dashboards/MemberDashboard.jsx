import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';

import { getNotifications } from '../../api/notification.api';
import { getPosts } from '../../api/forum.api';
import Pagination from '../../components/ui/Pagination';
import { useAuthStore } from '../../store/auth.store';
import './MemberDashboard.css';

function MemberDashboard() {
  const user = useAuthStore((state) => state.user);
  const [postsLoading, setPostsLoading] = useState(false);
  const [postsPage, setPostsPage] = useState(1);
  const [myPosts, setMyPosts] = useState([]);

  const [activityLoading, setActivityLoading] = useState(false);
  const [activityPage, setActivityPage] = useState(1);
  const [activity, setActivity] = useState([]);

  const pageSize = 8;
  const postPages = useMemo(() => Math.max(1, Math.ceil(myPosts.length / pageSize)), [myPosts.length]);
  const activityPages = useMemo(() => Math.max(1, Math.ceil(activity.length / pageSize)), [activity.length]);

  const pagedPosts = useMemo(() => {
    const start = (postsPage - 1) * pageSize;
    return myPosts.slice(start, start + pageSize);
  }, [myPosts, postsPage]);

  const pagedActivity = useMemo(() => {
    const start = (activityPage - 1) * pageSize;
    return activity.slice(start, start + pageSize);
  }, [activity, activityPage]);

  useEffect(() => {
    const load = async () => {
      if (!user?.id) return;
      setPostsLoading(true);
      try {
        const response = await getPosts({ page: 1, per_page: 50, sort: 'latest' });
        const mine = (response?.items || []).filter((post) => Number(post.author_id) === Number(user.id));
        setMyPosts(mine);
      } finally {
        setPostsLoading(false);
      }
    };
    void load();
  }, [user?.id]);

  useEffect(() => {
    const loadActivity = async () => {
      setActivityLoading(true);
      try {
        const response = await getNotifications();
        setActivity(response?.items || []);
      } finally {
        setActivityLoading(false);
      }
    };
    void loadActivity();
  }, []);

  return (
    <main className="dashboard-shell">
      <h1 className="dashboard-title">Member Dashboard</h1>

      <section className="member-grid">
        <article className="member-card">
          <h2 className="member-subtitle">My posts</h2>
          {postsLoading ? <p className="dashboard-text">Loading your posts...</p> : null}

          <div className="member-list">
            {pagedPosts.map((post) => (
              <Link key={post.id} className="member-row" to={`/posts/${post.thread_id || post.id}`}>
                <strong>{post.title}</strong>
                <p className="dashboard-text">{post.comment_count || 0} comments · {post.vote_count || 0} votes</p>
              </Link>
            ))}
            {!pagedPosts.length && !postsLoading ? <p className="dashboard-text">You have not created any posts yet.</p> : null}
          </div>

          <Pagination page={postsPage} totalPages={postPages} onPageChange={setPostsPage} />
        </article>

        <article className="member-card">
          <h2 className="member-subtitle">My notifications</h2>
          {activityLoading ? <p className="dashboard-text">Loading activity...</p> : null}
          <div className="member-list">
            {pagedActivity.map((item) => (
              <Link
                key={item.id}
                className="member-row"
                to={`/posts/${item?.payload?.thread_id || item?.post_id || ''}`}
              >
                <strong>{item.kind?.replace('_', ' ') || 'activity'}</strong>
                <p className="dashboard-text">{item.message}</p>
              </Link>
            ))}
            {!pagedActivity.length && !activityLoading ? <p className="dashboard-text">No activity yet.</p> : null}
          </div>

          <Pagination page={activityPage} totalPages={activityPages} onPageChange={setActivityPage} />
        </article>
      </section>
    </main>
  );
}

export default MemberDashboard;
