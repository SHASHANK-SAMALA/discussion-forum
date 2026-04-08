import { useState } from 'react';
import { Link } from 'react-router-dom';

import CommentEditor from './CommentEditor';
import Avatar from '../ui/Avatar';
import { formatDate } from '../../utils/formatDate';
import { useAuthStore } from '../../store/auth.store';
import { useUiStore } from '../../store/ui.store';
import UpvotersTooltip from '../votes/UpvotersTooltip';
import './CommentCard.css';

function ArrowUpIcon() {
  return (
    <svg viewBox="0 0 24 24" className="comment-action-icon" aria-hidden="true">
      <path d="M12 18V6M7 11l5-5 5 5" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function ArrowDownIcon() {
  return (
    <svg viewBox="0 0 24 24" className="comment-action-icon" aria-hidden="true">
      <path d="M12 6v12M7 13l5 5 5-5" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function CommentCard({ comment, onVote, onReply, onEdit, onDelete, children }) {
  const [replyOpen, setReplyOpen] = useState(false);
  const [editOpen, setEditOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const user = useAuthStore((state) => state.user);
  const addToast = useUiStore((state) => state.addToast);
  const canModerate = user?.role === 'admin' || user?.role === 'moderator';
  const isOwner = Number(user?.id) === Number(comment?.author_id);
  const canEdit = isOwner || canModerate;
  const canDelete = isOwner || canModerate;

  const handleReplySubmit = async (content, parentId) => {
    await onReply?.(content, parentId ?? comment.id);
    setReplyOpen(false);
  };

  const handleEditSubmit = async (content) => {
    await onEdit?.(comment.id, content);
    setEditOpen(false);
  };

  const handleShare = async () => {
    const url = `${window.location.origin}${window.location.pathname}#comment-${comment.id}`;
    try {
      await navigator.clipboard.writeText(url);
      addToast({ type: 'success', message: 'Comment URL copied to clipboard.' });
    } catch {
      addToast({ type: 'error', message: 'Unable to copy URL right now.' });
    }
  };

  const hasChildren = Boolean(children);

  return (
    <article id={`comment-${comment.id}`} className="comment-row">
      <div className="comment-avatar-wrapper">
        <Link to={`/user/${comment?.author_name || ''}`}>
          <Avatar name={comment?.author_name || 'Unknown'} src={comment?.author_avatar_url} size="md" />
        </Link>
      </div>
      
      <div className="comment-content-wrapper">
        <div className="comment-header">
          <Link to={`/user/${comment?.author_name || ''}`} className="comment-author-name">
            @{comment?.author_name || 'Unknown'}
          </Link>
          <span className="comment-time">{formatDate(comment?.created_at)}</span>
        </div>
        
        <div className="comment-text">
          {comment?.content || 'Comment placeholder'}
        </div>
        
        <div className="comment-actions">
          <button type="button" className="comment-action-btn icon-only" onClick={() => onVote?.(comment.id, 1)}>
            <ArrowUpIcon />
          </button>
          <span className="comment-vote-count">{comment?.vote_count || 0}</span>
          <button type="button" className="comment-action-btn icon-only" onClick={() => onVote?.(comment.id, -1)}>
            <ArrowDownIcon />
          </button>
          
          <UpvotersTooltip upvoters={comment.upvoters || []}>
            <button type="button" className="comment-action-btn text-btn">
              <span>Liked by</span>
            </button>
          </UpvotersTooltip>
          
          <button type="button" className="comment-action-btn text-btn" onClick={() => setReplyOpen((value) => !value)}>
            <span>{replyOpen ? 'Cancel' : 'Reply'}</span>
          </button>
          
          <button type="button" className="comment-action-btn text-btn" onClick={handleShare}>
            <span>Share</span>
          </button>
          
          {canEdit ? (
            <button type="button" className="comment-action-btn text-btn" onClick={() => setEditOpen((value) => !value)}>
              <span>{editOpen ? 'Cancel' : 'Edit'}</span>
            </button>
          ) : null}
          
          {canDelete ? (
            <button type="button" className="comment-action-btn text-btn danger" onClick={() => onDelete?.(comment.id)}>
              <span>Delete</span>
            </button>
          ) : null}
        </div>
        
        {replyOpen ? <CommentEditor onSubmit={handleReplySubmit} parentId={comment.id} submitLabel="Reply" /> : null}
        {editOpen ? (
          <CommentEditor
            onSubmit={handleEditSubmit}
            parentId={null}
            submitLabel="Save"
            initialValue={comment?.content || ''}
          />
        ) : null}
        
        {hasChildren ? (
          <div className="comment-replies-section">
            <button className="comment-toggle-replies" onClick={() => setCollapsed((v) => !v)}>
              <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" strokeWidth="2" fill="none" style={{ transform: collapsed ? 'rotate(-90deg)' : 'rotate(0deg)', transition: 'transform 0.2s', marginRight: '6px' }}>
                <path d="M6 9l6 6 6-6" />
              </svg>
              {collapsed ? 'Show more replies' : 'Hide replies'}
            </button>
            {!collapsed ? <div className="comment-children-container">{children}</div> : null}
          </div>
        ) : null}
      </div>
    </article>
  );
}

export default CommentCard;
