import { useEffect, useMemo, useState } from 'react';

import { deleteComment, deletePost, getComments, getPosts, updateComment, updatePost } from '../../api/forum.api';
import Pagination from '../../components/ui/Pagination';
import Button from '../../components/ui/Button';
import './ModeratorDashboard.css';

function ModeratorDashboard() {
  const [postsPage, setPostsPage] = useState(1);
  const [postsTotal, setPostsTotal] = useState(0);
  const [posts, setPosts] = useState([]);
  const [postsLoading, setPostsLoading] = useState(false);
  const [selectedPost, setSelectedPost] = useState(null);

  const [comments, setComments] = useState([]);
  const [commentsPage, setCommentsPage] = useState(1);
  const [commentsLoading, setCommentsLoading] = useState(false);

  const postsPerPage = 10;
  const commentsPerPage = 10;

  const totalPostPages = useMemo(() => Math.max(1, Math.ceil(postsTotal / postsPerPage)), [postsTotal]);
  const totalCommentPages = useMemo(() => Math.max(1, Math.ceil(comments.length / commentsPerPage)), [comments.length]);
  const pagedComments = useMemo(() => {
    const start = (commentsPage - 1) * commentsPerPage;
    return comments.slice(start, start + commentsPerPage);
  }, [comments, commentsPage]);

  const loadPosts = async () => {
    setPostsLoading(true);
    try {
      const response = await getPosts({ page: postsPage, per_page: postsPerPage, sort: 'latest' });
      const items = response?.items || [];
      setPosts(items);
      setPostsTotal(Number(response?.total || 0));
      setSelectedPost((prev) => {
        if (!items.length) return null;
        if (!prev) return items[0];
        return items.find((post) => post.id === prev.id) || items[0];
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
    void loadPosts();
  }, [postsPage]);

  useEffect(() => {
    const postRef = selectedPost?.thread_id || selectedPost?.id;
    if (!postRef) return;
    void loadComments(postRef);
  }, [selectedPost?.thread_id, selectedPost?.id]);

  const handleDeletePost = async (post) => {
    const confirmed = window.confirm(`Delete post: ${post.title}?`);
    if (!confirmed) return;
    await deletePost(post.thread_id || post.id);
    await loadPosts();
  };

  const handleEditPost = async (post) => {
    const nextTitle = window.prompt('Edit post title', post.title || '');
    if (nextTitle === null) return;

    const nextContent = window.prompt('Edit post content', post.content || '');
    if (nextContent === null) return;

    const title = nextTitle.trim();
    const content = nextContent.trim();
    if (!title || !content) return;

    await updatePost(post.thread_id || post.id, { title, content });
    await loadPosts();
  };

  const handleDeleteComment = async (commentId) => {
    const confirmed = window.confirm('Delete this comment?');
    if (!confirmed) return;
    await deleteComment(commentId);
    await loadComments(selectedPost?.thread_id || selectedPost?.id);
  };

  const handleEditComment = async (comment) => {
    const next = window.prompt('Edit comment', comment.content || '');
    if (next === null) return;
    const trimmed = next.trim();
    if (!trimmed) return;
    await updateComment(comment.id, { content: trimmed });
    await loadComments(selectedPost?.thread_id || selectedPost?.id);
  };

  return (
    <main className="dashboard-shell">
      <h1 className="dashboard-title">Moderator Dashboard</h1>

      <section className="mod-grid">
        <article className="mod-card">
          <h2 className="mod-subtitle">Recent posts</h2>
          {postsLoading ? <p className="dashboard-text">Loading posts...</p> : null}
          <div className="mod-list">
            {posts.map((post) => (
              <div key={post.id} className={`mod-row ${selectedPost?.id === post.id ? 'is-selected' : ''}`}>
                <button type="button" className="mod-select" onClick={() => setSelectedPost(post)}>
                  <strong>{post.title}</strong>
                  <p className="dashboard-text">by {post.author_name}</p>
                </button>
                <Button variant="ghost" size="sm" onClick={() => handleEditPost(post)}>
                  Edit
                </Button>
                <Button variant="danger" size="sm" onClick={() => handleDeletePost(post)}>
                  Delete
                </Button>
              </div>
            ))}
          </div>
          <Pagination page={postsPage} totalPages={totalPostPages} onPageChange={setPostsPage} />
        </article>

        <article className="mod-card">
          <h2 className="mod-subtitle">Comments in selected thread</h2>
          {commentsLoading ? <p className="dashboard-text">Loading comments...</p> : null}
          <div className="mod-list">
            {pagedComments.map((comment) => (
              <div key={comment.id} className="mod-row mod-comment-row">
                <div>
                  <strong>{comment.author_name}</strong>
                  <p className="dashboard-text">{comment.content}</p>
                </div>
                <div className="mod-actions">
                  <Button variant="ghost" size="sm" onClick={() => handleEditComment(comment)}>
                    Edit
                  </Button>
                  <Button variant="danger" size="sm" onClick={() => handleDeleteComment(comment.id)}>
                    Delete
                  </Button>
                </div>
              </div>
            ))}
            {!pagedComments.length && !commentsLoading ? <p className="dashboard-text">No comments found.</p> : null}
          </div>
          <Pagination page={commentsPage} totalPages={totalCommentPages} onPageChange={setCommentsPage} />
        </article>
      </section>
    </main>
  );
}

export default ModeratorDashboard;
