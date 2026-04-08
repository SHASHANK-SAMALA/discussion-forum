import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../../store/auth.store';
import { useUiStore } from '../../store/ui.store';
import CommentEditor from '../comments/CommentEditor';
import Button from '../ui/Button';
import CommentTree from '../comments/CommentTree';
import VoteButton from '../votes/VoteButton';
import UpvotersTooltip from '../votes/UpvotersTooltip';
import PostEditModal from './PostEditModal';
import FormattedContent from './FormattedContent';
import { formatDate } from '../../utils/formatDate';
import './PostDetail.css';

function PostDetail({
  post,
  comments,
  onSubmitComment,
  onVote,
  onCommentVote,
  onCommentEdit,
  onCommentDelete,
  onDeletePost,
  onEditPost,
}) {
  const user = useAuthStore((state) => state.user);
  const addToast = useUiStore((state) => state.addToast);
  const [showEdit, setShowEdit] = useState(false);

  if (!post) {
    return <section className="post-detail">Loading post...</section>;
  }

  const canModerate = user?.role === 'admin' || user?.role === 'moderator';
  const hasEditPrivilege = Number(user?.id) === Number(post?.author_id) || canModerate;
  const canDeletePost = Number(user?.id) === Number(post?.author_id) || canModerate;

  const handleSharePost = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      addToast({ type: 'success', message: 'Post URL copied to clipboard.' });
    } catch {
      addToast({ type: 'error', message: 'Unable to copy URL right now.' });
    }
  };

  return (
    <section className="post-detail">
      <h2 className="post-detail-title">{post.title}</h2>
      <FormattedContent content={post.content} />
      <p className="post-detail-text">
        by <Link to={`/user/${post.author_name}`}>{post.author_name}</Link> · {formatDate(post.created_at)}
      </p>
      <VoteButton 
        score={post.vote_count || 0} 
        onUpvote={() => onVote(1)} 
        onDownvote={() => onVote(-1)} 
      />
      
      <div className="post-detail-actions">
        <UpvotersTooltip upvoters={post.upvoters || []}>
          <Button variant="ghost" size="sm">
            Liked by
          </Button>
        </UpvotersTooltip>
        <Button variant="ghost" size="sm" onClick={handleSharePost}>
          Share
        </Button>
        {hasEditPrivilege ? (
          <Button variant="ghost" size="sm" onClick={() => setShowEdit(true)}>
            Edit post
          </Button>
        ) : null}
        {canDeletePost ? (
          <Button variant="danger" size="sm" onClick={onDeletePost}>
            Delete post
          </Button>
        ) : null}
      </div>
      
      <PostEditModal
        post={post}
        isOpen={showEdit}
        onClose={() => setShowEdit(false)}
        onSave={async (data) => {
          await onEditPost(data);
          setShowEdit(false);
        }}
      />

      <CommentEditor onSubmit={onSubmitComment} submitLabel="Comment" />
      <CommentTree
        comments={comments}
        onVote={onCommentVote}
        onReply={onSubmitComment}
        onEdit={onCommentEdit}
        onDelete={onCommentDelete}
      />
    </section>
  );
}

export default PostDetail;
