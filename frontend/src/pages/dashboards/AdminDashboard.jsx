import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';

import { getAdminUsers, updateUserRole } from '../../api/auth.api';
import { deleteComment, deletePost, getComments, getPosts, updateComment } from '../../api/forum.api';
import Pagination from '../../components/ui/Pagination';
import Button from '../../components/ui/Button';
import './AdminDashboard.css';

function AdminDashboard() {
  const [userQuery, setUserQuery] = useState('');
  const [usersPage, setUsersPage] = useState(1);
  const [usersTotal, setUsersTotal] = useState(0);
  const [users, setUsers] = useState([]);
  const [usersLoading, setUsersLoading] = useState(false);

  const [postsPage, setPostsPage] = useState(1);
  const [postsTotal, setPostsTotal] = useState(0);
  const [posts, setPosts] = useState([]);
  const [postsLoading, setPostsLoading] = useState(false);
  const [selectedPost, setSelectedPost] = useState(null);

  const [comments, setComments] = useState([]);
  const [commentsPage, setCommentsPage] = useState(1);
  const [commentsPerPage] = useState(10);
  const [commentsLoading, setCommentsLoading] = useState(false);

  const usersPerPage = 10;
  const postsPerPage = 10;

  const usersPages = useMemo(() => Math.max(1, Math.ceil(usersTotal / usersPerPage)), [usersTotal]);
  const postsPages = useMemo(() => Math.max(1, Math.ceil(postsTotal / postsPerPage)), [postsTotal]);
  const commentsPages = useMemo(
    () => Math.max(1, Math.ceil((comments?.length || 0) / commentsPerPage)),
    [comments, commentsPerPage]
  );
  const pagedComments = useMemo(() => {
    const start = (commentsPage - 1) * commentsPerPage;
    return comments.slice(start, start + commentsPerPage);
  }, [comments, commentsPage, commentsPerPage]);

  const loadUsers = async () => {
    setUsersLoading(true);
    try {
      const response = await getAdminUsers({ page: usersPage, per_page: usersPerPage, q: userQuery });
      setUsers(response?.items || []);
      setUsersTotal(Number(response?.total || 0));
    } finally {
      setUsersLoading(false);
    }
  };

  const loadPosts = async () => {
    setPostsLoading(true);
    try {
      const response = await getPosts({ page: postsPage, per_page: postsPerPage, sort: 'latest' });
      const nextPosts = response?.items || [];
      setPosts(nextPosts);
      setPostsTotal(Number(response?.total || 0));
      setSelectedPost((prev) => {
        if (!nextPosts.length) {
          return null;
        }
        if (!prev) {
          return nextPosts[0];
        }
        const existing = nextPosts.find((post) => post.id === prev.id);
        return existing || nextPosts[0];
      });
    } finally {
      setPostsLoading(false);
    }
  };

  const loadComments = async (postRef) => {
    if (!postRef) {
      setComments([]);
      return;
    }
    setCommentsLoading(true);
    try {
      const response = await getComments(postRef);
      setComments(response?.items || []);
      setCommentsPage(1);
    } finally {
      setCommentsLoading(false);
    }
  };

  useEffect(() => {
    void loadUsers();
  }, [usersPage, userQuery]);

  useEffect(() => {
    void loadPosts();
  }, [postsPage]);

  useEffect(() => {
    const postRef = selectedPost?.thread_id || selectedPost?.id;
    if (!postRef) {
      setComments([]);
      return;
    }
    void loadComments(postRef);
  }, [selectedPost?.thread_id, selectedPost?.id]);

  useEffect(() => {
    const handler = (event) => {
      const payload = event?.detail;
      if (!payload) return;
      if (payload.type === 'new_post') {
        void loadPosts();
      }
      if (payload.type === 'new_comment' || payload.type === 'comment_updated' || payload.type === 'comment_deleted') {
        if (payload?.data?.thread_id && payload.data.thread_id === selectedPost?.thread_id) {
          void loadComments(selectedPost.thread_id);
          void loadPosts();
        }
      }
      if (payload.type === 'vote_update') {
        void loadPosts();
      }
    };

    window.addEventListener('forum_event', handler);
    return () => window.removeEventListener('forum_event', handler);
  }, [selectedPost?.thread_id]);

  const handleRoleChange = async (userId, role) => {
    await updateUserRole(userId, { role });
    await loadUsers();
  };

  const handleDeletePost = async (post) => {
    const confirmed = window.confirm(`Delete post: ${post.title}?`);
    if (!confirmed) return;
    await deletePost(post.thread_id || post.id);
    await loadPosts();
  };

  const handleDeleteComment = async (commentId) => {
    const confirmed = window.confirm('Delete this comment?');
    if (!confirmed) return;
    await deleteComment(commentId);
    if (selectedPost?.thread_id || selectedPost?.id) {
      await loadComments(selectedPost.thread_id || selectedPost.id);
    }
    await loadPosts();
  };

  const handleEditComment = async (comment) => {
    const next = window.prompt('Edit comment', comment.content || '');
    if (next === null) return;
    const trimmed = next.trim();
    if (!trimmed) return;
    await updateComment(comment.id, { content: trimmed });
    if (selectedPost?.thread_id || selectedPost?.id) {
      await loadComments(selectedPost.thread_id || selectedPost.id);
    }
  };

  return (
    <main className="dashboard-shell">
      <h1 className="dashboard-title">Admin Dashboard</h1>

      <section className="admin-grid">
        <article className="admin-card">
          <div className="admin-card-head">
            <h2 className="admin-subtitle">User role management</h2>
            <input
              className="admin-input"
              value={userQuery}
              onChange={(e) => {
                setUsersPage(1);
                setUserQuery(e.target.value);
              }}
              placeholder="Search by username/email"
            />
          </div>

          {usersLoading ? <p className="dashboard-text">Loading users...</p> : null}

          <div className="admin-list">
            {users.map((user) => (
              <div key={user.id} className="admin-row">
                <div className="admin-user-info">
                  <Link to={`/user/${user.username}`} className="admin-user-link">
                    <strong>{user.username}</strong>
                  </Link>
                  <p className="dashboard-text">{user.email}</p>
                </div>
                <select
                  className="admin-select"
                  value={user.role}
                  onChange={(e) => handleRoleChange(user.id, e.target.value)}
                >
                  <option value="member">Member</option>
                  <option value="moderator">Moderator</option>
                  <option value="admin">Admin</option>
                </select>
              </div>
            ))}
          </div>

          <Pagination page={usersPage} totalPages={usersPages} onPageChange={setUsersPage} />
        </article>

        <article className="admin-card">
          <div className="admin-card-head">
            <h2 className="admin-subtitle">Post moderation</h2>
          </div>

          {postsLoading ? <p className="dashboard-text">Loading posts...</p> : null}

          <div className="admin-list">
            {posts.map((post) => (
              <div key={post.id} className={`admin-row ${selectedPost?.id === post.id ? 'is-selected' : ''}`}>
                <button type="button" className="admin-post-btn" onClick={() => setSelectedPost(post)}>
                  <strong>{post.title}</strong>
                  <p className="dashboard-text">by {post.author_name}</p>
                </button>
                <Button size="sm" variant="danger" onClick={() => handleDeletePost(post)}>
                  Delete
                </Button>
              </div>
            ))}
          </div>

          <Pagination page={postsPage} totalPages={postsPages} onPageChange={setPostsPage} />
        </article>
      </section>

      <section className="admin-card">
        <div className="admin-card-head">
          <h2 className="admin-subtitle">Comment moderation</h2>
          <p className="dashboard-text">
            {selectedPost ? `Thread: ${selectedPost.title}` : 'Select a thread to moderate comments'}
          </p>
        </div>

        {commentsLoading ? <p className="dashboard-text">Loading comments...</p> : null}

        <div className="admin-list">
          {pagedComments.map((comment) => (
            <div key={comment.id} className="admin-row admin-comment-row">
              <div>
                <strong>{comment.author_name}</strong>
                <p className="dashboard-text">{comment.content}</p>
              </div>
              <div className="admin-actions">
                <Button size="sm" variant="ghost" onClick={() => handleEditComment(comment)}>
                  Edit
                </Button>
                <Button size="sm" variant="danger" onClick={() => handleDeleteComment(comment.id)}>
                  Delete
                </Button>
              </div>
            </div>
          ))}
          {!pagedComments.length && !commentsLoading ? <p className="dashboard-text">No comments found.</p> : null}
        </div>

        <Pagination page={commentsPage} totalPages={commentsPages} onPageChange={setCommentsPage} />
      </section>
    </main>
  );
}

export default AdminDashboard;
