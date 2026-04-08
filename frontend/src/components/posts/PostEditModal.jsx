import { useEffect, useRef, useState } from 'react';
import { uploadMedia } from '../../api/forum.api';
import Button from '../ui/Button';
import './PostEditModal.css';

function PostEditModal({ post, isOpen, onClose, onSave }) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [saving, setSaving] = useState(false);
  const [mediaUploading, setMediaUploading] = useState(false);
  const [mediaError, setMediaError] = useState('');
  const initializedPostId = useRef(null);

  useEffect(() => {
    if (!isOpen) {
      initializedPostId.current = null;
      return;
    }

    if (post && initializedPostId.current !== post.id) {
      setTitle(post.title || '');
      setContent(post.content || '');
      setMediaError('');
      initializedPostId.current = post.id;
    }
  }, [isOpen, post?.id]);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    setSaving(true);
    await onSave({ title: title.trim(), content: content.trim() });
    setSaving(false);
  };

  const handleMediaChange = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setMediaError('');
    setMediaUploading(true);
    try {
      const result = await uploadMedia(file);
      const url = result?.url;
      if (!url) {
        setMediaError('Upload did not return a URL.');
        return;
      }

      const snippet = result.kind === 'image'
        ? `\n\n![image](${url})\n\n`
        : `\n\nVideo: ${url}\n\n`;
      setContent((prev) => (prev || '') + snippet);
    } catch (err) {
      const message =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        'Failed to upload media';
      setMediaError(message);
    } finally {
      setMediaUploading(false);
      event.target.value = '';
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content post-edit-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Edit Post</h2>
          <button type="button" className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <form onSubmit={handleSubmit} className="post-edit-form">
          <div className="post-edit-form-group">
            <label htmlFor="edit-title">Title</label>
            <input 
              id="edit-title" 
              value={title} 
              onChange={(e) => setTitle(e.target.value)} 
              className="post-edit-input" 
              placeholder="Edit post title"
              minLength={2}
              required 
            />
          </div>
          <div className="post-edit-form-group">
            <label htmlFor="edit-content">Content</label>
            <textarea 
              id="edit-content" 
              value={content} 
              onChange={(e) => setContent(e.target.value)} 
              className="post-edit-textarea" 
              placeholder="Edit post content"
              rows="10" 
              required 
            />
          </div>
          <div className="post-edit-media">
            <label className="post-edit-media-label">
              Attach image or video (10MB max)
              <input
                type="file"
                accept="image/*,video/*"
                onChange={handleMediaChange}
                disabled={mediaUploading || saving}
              />
            </label>
            {mediaUploading && <span className="post-edit-media-status">Uploading...</span>}
            {mediaError && <span className="post-edit-media-error">{mediaError}</span>}
          </div>
          <div className="modal-actions">
            <Button type="button" variant="ghost" onClick={onClose} disabled={saving}>Cancel</Button>
            <Button type="submit" disabled={saving || mediaUploading}>{saving ? 'Saving...' : 'Save Changes'}</Button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default PostEditModal;
