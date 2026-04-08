import Spinner from '../ui/Spinner';
import PostCard from './PostCard';
import './PostList.css';

function PostList({ posts, loading }) {
  if (loading && !posts.length) {
    return (
      <div className="post-list-empty">
        <Spinner />
      </div>
    );
  }

  if (!posts.length) {
    return (
      <div className="post-list-empty">
        <p className="post-list-empty-text">No posts yet. Be the first to start a discussion!</p>
      </div>
    );
  }

  return (
    <div className="post-list">
      {posts.map((post) => (
        <PostCard key={post.id || post.thread_id} post={post} />
      ))}
    </div>
  );
}

export default PostList;
