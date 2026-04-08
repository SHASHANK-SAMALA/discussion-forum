import { useState } from 'react';

import { uploadMedia } from '../../api/forum.api';
import Button from '../ui/Button';
import Input from '../ui/Input';
import './PostEditor.css';

function PostEditor({ onSubmit, loading = false }) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [tags, setTags] = useState('');
  const [mediaUploading, setMediaUploading] = useState(false);
  const [mediaError, setMediaError] = useState('');
  const normalizedTitle = title.trim();
  const normalizedContent = content.trim();

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (normalizedTitle.length < 2 || !normalizedContent) {
      return;
    }

    await onSubmit({
      title: normalizedTitle,
      content: normalizedContent,
      tags: tags
        .split(',')
        .map((item) => item.trim())
        .filter(Boolean),
    });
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

      // For now we simply append the URL into the content so the backend
      // does not need schema changes. You can style/display it on the
      // post detail page.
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
      // allow picking the same file again if user wants to retry
      event.target.value = '';
    }
  };

  return (
    <form className="post-editor" onSubmit={handleSubmit}>
      <Input
        label="Title"
        name="title"
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        placeholder="Create post title"
      />
      <Input
        label="Tags (comma separated)"
        name="tags"
        value={tags}
        onChange={(event) => setTags(event.target.value)}
        placeholder="react, fastapi"
      />
      <label htmlFor="post-content" className="post-editor-label">
        Content
      </label>
      <textarea
        id="post-content"
        className="post-editor-content"
        placeholder="Post content"
        value={content}
        onChange={(event) => setContent(event.target.value)}
      />
      <div className="post-editor-media">
        <label className="post-editor-media-label">
          Attach image or video (10MB max)
          <input
            type="file"
            accept="image/*,video/*"
            onChange={handleMediaChange}
            disabled={mediaUploading || loading}
          />
        </label>
        {mediaUploading && <span className="post-editor-media-status">Uploading...</span>}
        {mediaError && <span className="post-editor-media-error">{mediaError}</span>}
      </div>
      <Button
        type="submit"
        loading={loading}
        disabled={normalizedTitle.length < 2 || !normalizedContent || mediaUploading}
      >
        Create post
      </Button>
    </form>
  );
}

export default PostEditor;
