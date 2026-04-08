import { useMemo, useState } from 'react';

import CommentCard from './CommentCard';
import './CommentTree.css';

const DEFAULT_ROOT_BATCH = 8;
const DEFAULT_REPLY_BATCH = 2;

function CommentTree({ comments = [], onVote, onReply, onEdit, onDelete }) {
  const [expandedByParent, setExpandedByParent] = useState({});

  const commentsByParent = useMemo(() => {
    const map = new Map();
    comments.forEach((comment) => {
      const parentKey = comment.parent_id ?? 'root';
      const siblings = map.get(parentKey) ?? [];
      siblings.push(comment);
      map.set(parentKey, siblings);
    });
    return map;
  }, [comments]);

  const renderBranch = (parentId = null, depth = 0) => {
    const key = parentId ?? 'root';
    const branch = commentsByParent.get(key) ?? [];
    const defaultBatch = depth === 0 ? DEFAULT_ROOT_BATCH : DEFAULT_REPLY_BATCH;
    const visibleCount = expandedByParent[key] || defaultBatch;
    const visible = branch.slice(0, visibleCount);
    const hasMore = visibleCount < branch.length;

    return (
      <>
        {visible.map((comment) => (
          <div key={comment.id} className={depth > 0 ? 'comment-tree-child' : ''}>
            <CommentCard comment={comment} onVote={onVote} onReply={onReply} onEdit={onEdit} onDelete={onDelete}>
              {renderBranch(comment.id, depth + 1)}
            </CommentCard>
          </div>
        ))}
        {hasMore ? (
          <button
            type="button"
            className="comment-tree-more"
            onClick={() =>
              setExpandedByParent((prev) => ({
                ...prev,
                [key]: Math.min((prev[key] || defaultBatch) + defaultBatch, branch.length),
              }))
            }
          >
            Show more replies ({branch.length - visibleCount})
          </button>
        ) : null}
      </>
    );
  };

  if (!comments.length) {
    return <p className="comment-tree-empty">No comments yet.</p>;
  }

  return <div className="comment-tree">{renderBranch()}</div>;
}

export default CommentTree;
