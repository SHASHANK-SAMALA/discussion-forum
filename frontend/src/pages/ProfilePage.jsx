import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { changePassword, deleteAccount, me, updateProfile } from '../api/auth.api';
import { uploadMedia } from '../api/forum.api';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import { useAuthStore } from '../store/auth.store';
import { useUiStore } from '../store/ui.store';
import './ProfilePage.css';

function ProfilePage() {
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const setUser = useAuthStore((state) => state.setUser);
  const logout = useAuthStore((state) => state.logout);
  const addToast = useUiStore((state) => state.addToast);
  const [profileLoading, setProfileLoading] = useState(false);
  const [passwordLoading, setPasswordLoading] = useState(false);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [avatarUploading, setAvatarUploading] = useState(false);
  const [name, setName] = useState(user?.name || '');
  const [avatarUrl, setAvatarUrl] = useState(user?.avatar_url || '');
  const [bio, setBio] = useState(user?.bio || '');
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [deletePassword, setDeletePassword] = useState('');
  const fileInputRef = useRef(null);

  useEffect(() => {
    const load = async () => {
      try {
        const fresh = await me();
        setUser(fresh);
        setName(fresh?.name || '');
        setAvatarUrl(fresh?.avatar_url || '');
        setBio(fresh?.bio || '');
      } catch {
        // ignore
      }
    };
    load();
  }, [setUser]);

  const handleSave = async (event) => {
    event.preventDefault();
    if (profileLoading) return;
    setProfileLoading(true);
    try {
      const updated = await updateProfile({
        name: name.trim() || null,
        avatar_url: avatarUrl.trim() || null,
        bio: bio.trim() || null,
      });
      setUser(updated);
      addToast({ type: 'success', message: 'Profile updated.' });
    } catch (err) {
      addToast({ type: 'danger', message: err?.response?.data?.detail || 'Failed to update profile' });
    } finally {
      setProfileLoading(false);
    }
  };

  const handlePassword = async (event) => {
    event.preventDefault();
    if (!currentPassword || !newPassword || passwordLoading) return;
    setPasswordLoading(true);
    try {
      await changePassword({ current_password: currentPassword, new_password: newPassword });
      setCurrentPassword('');
      setNewPassword('');
      addToast({ type: 'success', message: 'Password updated.' });
    } catch (err) {
      addToast({ type: 'danger', message: err?.response?.data?.detail || 'Failed to update password' });
    } finally {
      setPasswordLoading(false);
    }
  };

  const handleDeleteAccount = async (event) => {
    event.preventDefault();
    if (!deletePassword || deleteLoading) return;

    const confirmed = window.confirm('This will permanently remove your account and cannot be undone. Continue?');
    if (!confirmed) return;

    setDeleteLoading(true);
    try {
      await deleteAccount({ password: deletePassword });
      logout();
      addToast({ type: 'success', message: 'Account deleted permanently.' });
      navigate('/register');
    } catch (err) {
      addToast({ type: 'danger', message: err?.response?.data?.detail || 'Failed to delete account' });
    } finally {
      setDeleteLoading(false);
      setDeletePassword('');
    }
  };

  const handleAvatarUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setAvatarUploading(true);
    try {
      const response = await uploadMedia(file);
      const uploadedUrl = response?.path || response?.url;
      if (uploadedUrl) {
        setAvatarUrl(uploadedUrl);
        addToast({ type: 'success', message: 'Avatar uploaded. Click "Save changes" to apply it.' });
      } else {
        addToast({ type: 'danger', message: 'Failed to get image URL from upload response' });
      }
    } catch (err) {
      addToast({ type: 'danger', message: err?.response?.data?.detail || 'Failed to upload avatar' });
    } finally {
      setAvatarUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  return (
    <main className="profile-page">
      <section className="profile-hero">
        <div className="profile-avatar-wrap" aria-hidden="true">
          {avatarUrl ? <img className="profile-avatar" src={avatarUrl} alt="" /> : <span className="profile-avatar-fallback">{(user?.username || user?.email || 'U').slice(0, 1).toUpperCase()}</span>}
        </div>
        <div className="profile-hero-content">
          <h1 className="profile-title">{name || user?.username || 'Profile'}</h1>
          <p className="profile-text">@{user?.username || 'member'} · {user?.role || 'member'}</p>
          <div className="profile-meta-grid">
            <div className="profile-meta-item">
              <span className="profile-meta-label">Email</span>
              <strong>{user?.email || 'Not set'}</strong>
            </div>
            <div className="profile-meta-item">
              <span className="profile-meta-label">Status</span>
              <strong>{user?.is_active ? 'Active' : 'Inactive'}</strong>
            </div>
            <div className="profile-meta-item">
              <span className="profile-meta-label">User ID</span>
              <strong>#{user?.id || '-'}</strong>
            </div>
          </div>
        </div>
      </section>

      <p className="profile-text">Manage your public profile and security settings.</p>

      <form className="profile-form" onSubmit={handleSave}>
        <h2 className="profile-subtitle">Public profile</h2>
        <Input label="Display name" name="name" value={name} onChange={(e) => setName(e.target.value)} />
        <Input
          label="Avatar URL"
          name="avatarUrl"
          value={avatarUrl}
          onChange={(e) => setAvatarUrl(e.target.value)}
          placeholder="https://…"
        />
        <div className="profile-upload-section">
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleAvatarUpload}
            style={{ display: 'none' }}
            aria-label="Upload avatar"
          />
          <Button
            type="button"
            variant="ghost"
            onClick={() => fileInputRef.current?.click()}
            loading={avatarUploading}
            disabled={avatarUploading}
          >
            Or upload image
          </Button>
        </div>
        <label className="profile-label">
          Bio
          <textarea className="profile-textarea" value={bio} onChange={(e) => setBio(e.target.value)} />
        </label>
        <Button type="submit" loading={profileLoading}>
          Save changes
        </Button>
      </form>

      <div className="profile-divider" />

      <form className="profile-form" onSubmit={handlePassword}>
        <h2 className="profile-subtitle">Change password</h2>
        <Input
          label="Current password"
          name="currentPassword"
          type="password"
          value={currentPassword}
          onChange={(e) => setCurrentPassword(e.target.value)}
        />
        <Input
          label="New password"
          name="newPassword"
          type="password"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
        />
        <Button
          type="submit"
          variant="ghost"
          loading={passwordLoading}
          disabled={!currentPassword || !newPassword || passwordLoading}
        >
          Update password
        </Button>
      </form>

      <div className="profile-divider" />

      <form className="profile-form" onSubmit={handleDeleteAccount}>
        <h2 className="profile-subtitle">Exit forum</h2>
        <p className="profile-text">Delete your account and remove your access permanently.</p>
        <Input
          label="Confirm password"
          name="deletePassword"
          type="password"
          value={deletePassword}
          onChange={(e) => setDeletePassword(e.target.value)}
        />
        <Button type="submit" variant="danger" loading={deleteLoading} disabled={!deletePassword || deleteLoading}>
          Delete my account
        </Button>
      </form>
    </main>
  );
}

export default ProfilePage;
