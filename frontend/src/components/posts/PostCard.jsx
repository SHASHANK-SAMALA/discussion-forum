import { Link, useNavigate } from 'react-router-dom';
import { formatDate } from '../../utils/formatDate';
import { useUiStore } from '../../store/ui.store';
import FormattedContent from './FormattedContent';
import './PostCard.css';

function CommentIcon() {
  return (
    <svg viewBox="0 0 20 20" className="post-card-action-icon" fill="currentColor">
      <path fillRule="evenodd" d="M18 10c0 3.866-3.582 7-8 7a8.841 8.841 0 01-4.083-.98L2 17l1.338-3.123C2.493 12.767 2 11.434 2 10c0-3.866 3.582-7 8-7s8 3.134 8 7zM7 9H5v2h2V9zm8 0h-2v2h2V9zm-4 0H9v2h2V9z" clipRule="evenodd" />
    </svg>
  );
}

function UpArrow() {
  return (
    <svg viewBox="0 0 20 20" className="post-vote-icon" fill="currentColor">
      <path d="M10 3l7 7h-4v7H7v-7H3l7-7z" />
    </svg>
  );
}

function ShareIcon() {
  return (
    <svg viewBox="0 0 20 20" className="post-card-action-icon" fill="currentColor">
      <path d="M15 8a3 3 0 10-2.977-2.63l-4.94 2.47a3 3 0 100 4.319l4.94 2.47a3 3 0 10.895-1.789l-4.94-2.47a3.027 3.027 0 000-.74l4.94-2.47C13.456 7.68 14.19 8 15 8z" />
    </svg>
  );
}

function PostCard({ post }) {
  const navigate = useNavigate();
  const addToast = useUiStore((state) => state.addToast);
  const postRef = post?.thread_id || post?.id;
  const voteCount = post?.vote_count ?? 0;
  const commentCount = post?.comment_count ?? 0;

  const handleCardClick = (e) => {
    if (e.target.closest('a') || e.target.closest('button')) {
      return;
    }
    navigate(`/posts/${postRef}`);
  };

  const handleShareClick = async (e) => {
    e.preventDefault();
    const url = `${window.location.origin}/posts/${postRef}`;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(url);
      } else {
        const input = document.createElement('input');
        input.value = url;
        document.body.appendChild(input);
        input.select();
        document.execCommand('copy');
        document.body.removeChild(input);
      }
      addToast({ type: 'success', message: 'Post URL copied to clipboard.' });
    } catch {
      addToast({ type: 'error', message: 'Unable to copy URL right now.' });
    }
  };

  return (
    <article className="post-card" id={`post-${postRef}`} onClick={handleCardClick}>
      {/* ── Vote Column ── */}
      <div className="post-card-votes">
        <UpArrow />
        <span className="post-card-vote-count">{voteCount}</span>
      </div>

      {/* ── Content Column ── */}
      <div className="post-card-body">
        <div className="post-card-meta">
          <Link to={`/user/${post?.author_name || ''}`} className="post-card-author">
            u/{post?.author_name || 'unknown'}
          </Link>
          <span className="post-card-dot">·</span>
          <span className="post-card-time">{formatDate(post?.created_at)}</span>
        </div>

        <h3 className="post-card-title">
          <Link to={`/posts/${postRef}`}>{post?.title || 'Untitled post'}</Link>
        </h3>

        {post?.content ? (
          <FormattedContent content={post.content} previewMode={true} />
        ) : null}

        <div className="post-card-actions">
          <Link to={`/posts/${postRef}`} className="post-card-action">
            <CommentIcon />
            <span>{commentCount} {commentCount === 1 ? 'Comment' : 'Comments'}</span>
          </Link>
          <button
            type="button"
            className="post-card-action"
            onClick={handleShareClick}
          >
            <ShareIcon />
            <span>Share</span>
          </button>
        </div>
      </div>
    </article>
  );
}

export default PostCard;
