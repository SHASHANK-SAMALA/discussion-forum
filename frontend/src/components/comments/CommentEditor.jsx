import { useEffect, useRef, useState } from 'react';

import { suggestUsers } from '../../api/auth.api';
import Button from '../ui/Button';
import './CommentEditor.css';

function CommentEditor({ onSubmit, parentId = null, submitLabel = 'Reply', initialValue = '' }) {
  const [content, setContent] = useState(initialValue);
  const [mentionQuery, setMentionQuery] = useState('');
  const [mentionRange, setMentionRange] = useState(null);
  const [suggestions, setSuggestions] = useState([]);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);
  const textAreaRef = useRef(null);

  useEffect(() => {
    setContent(initialValue);
  }, [initialValue]);

  useEffect(() => {
    if (!mentionRange) {
      setSuggestions([]);
      return;
    }

    const timeoutId = setTimeout(async () => {
      setLoadingSuggestions(true);
      try {
        const items = await suggestUsers({ q: mentionQuery, limit: 8 });
        setSuggestions(Array.isArray(items) ? items : []);
      } catch {
        setSuggestions([]);
      } finally {
        setLoadingSuggestions(false);
      }
    }, 150);

    return () => clearTimeout(timeoutId);
  }, [mentionQuery, mentionRange]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!content.trim()) {
      return;
    }

    await onSubmit(content.trim(), parentId);
    setContent('');
    setMentionRange(null);
    setMentionQuery('');
    setSuggestions([]);
  };

  const handleChange = (event) => {
    const value = event.target.value;
    setContent(value);

    const caret = event.target.selectionStart ?? value.length;
    const prefix = value.slice(0, caret);
    const match = prefix.match(/(?:^|\s)@([A-Za-z0-9_]*)$/);
    if (!match) {
      setMentionRange(null);
      setMentionQuery('');
      setSuggestions([]);
      return;
    }

    const query = match[1] || '';
    const atIndex = caret - query.length - 1;
    setMentionRange({ start: atIndex, end: caret });
    setMentionQuery(query);
  };

  const applySuggestion = (username) => {
    if (!mentionRange) {
      return;
    }

    const before = content.slice(0, mentionRange.start + 1);
    const after = content.slice(mentionRange.end);
    const spacer = after.startsWith(' ') || !after ? '' : ' ';
    const next = `${before}${username}${spacer}${after}`;
    setContent(next);
    setMentionRange(null);
    setMentionQuery('');
    setSuggestions([]);

    const cursor = before.length + username.length + spacer.length;
    requestAnimationFrame(() => {
      if (textAreaRef.current) {
        textAreaRef.current.focus();
        textAreaRef.current.setSelectionRange(cursor, cursor);
      }
    });
  };

  return (
    <form className="comment-editor" onSubmit={handleSubmit}>
      <textarea
        ref={textAreaRef}
        className="comment-editor-input"
        placeholder="Write a comment..."
        value={content}
        onChange={handleChange}
      />
      {mentionRange ? (
        <div className="comment-editor-mentions">
          {loadingSuggestions ? (
            <p className="comment-editor-mention-empty">Loading users...</p>
          ) : suggestions.length ? (
            suggestions.map((user) => (
              <button
                key={user.id}
                type="button"
                className="comment-editor-mention-item"
                onClick={() => applySuggestion(user.username)}
              >
                @{user.username}
                {user.name ? <span className="comment-editor-mention-name"> ({user.name})</span> : null}
              </button>
            ))
          ) : (
            <p className="comment-editor-mention-empty">No matching users</p>
          )}
        </div>
      ) : null}
      <Button type="submit" disabled={!content.trim()} size="sm">
        {submitLabel}
      </Button>
    </form>
  );
}

export default CommentEditor;
