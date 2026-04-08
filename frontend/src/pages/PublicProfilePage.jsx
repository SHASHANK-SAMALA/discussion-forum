import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getUserProfileByUsername } from '../api/auth.api';
import { getUserPosts } from '../api/forum.api';
import PostList from '../components/posts/PostList';
import Avatar from '../components/ui/Avatar';
import './PublicProfilePage.css';

function PublicProfilePage() {
  const { username } = useParams();
  const [profile, setProfile] = useState(null);
  const [posts, setPosts] = useState([]);
  const [totalPosts, setTotalPosts] = useState(0);
  const [postsLoading, setPostsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchProfileData = async () => {
      setError(null);
      setProfile(null);
      setPosts([]);
      setTotalPosts(0);
      setPostsLoading(true);

      try {
        const userProfile = await getUserProfileByUsername(username);
        setProfile(userProfile);

        try {
          // Fetch their posts, default to 1st page.
          // Note: using pagination here is possible, but keeping it simple for now.
          const userPosts = await getUserPosts(username, { page: 1, per_page: 20 });
          setPosts(userPosts.items || []);
          setTotalPosts(userPosts.total ?? userPosts.items?.length ?? 0);
        } catch (postErr) {
          console.error('Failed to load posts', postErr);
        }
      } catch (err) {
        setError(err?.response?.data?.detail || 'User not found');
      } finally {
        setPostsLoading(false);
      }
    };

    if (username) {
      fetchProfileData();
    }
  }, [username]);

  if (error) {
    return (
      <main className="public-profile-page">
        <div className="public-profile-error">
          <h2>Error</h2>
          <p>{error}</p>
          <Link to="/" className="public-profile-back">Return Home</Link>
        </div>
      </main>
    );
  }

  if (!profile && postsLoading) {
    return <main className="public-profile-page"><p>Loading profile...</p></main>;
  }

  if (!profile) return null;

  const joinedLabel = profile.created_at
    ? new Date(profile.created_at).toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'long',
      })
    : null;

  return (
    <main className="public-profile-page">
      <section className={`public-profile-hero${profile.is_active === false ? ' public-profile-hero--inactive' : ''}`}>
        <Avatar name={profile.name || profile.username} src={profile.avatar_url} size="2xl" />
        <div className="public-profile-info">
          <h1 className="public-profile-name">{profile.name || profile.username}</h1>
          <p className="public-profile-handle">@{profile.username} · {profile.role}</p>
          <div className="public-profile-meta">
            <span className={`public-profile-status ${profile.is_active ? 'public-profile-status--active' : 'public-profile-status--inactive'}`}>
              {profile.is_active ? 'Active' : 'Inactive'}
            </span>
            {joinedLabel && <span className="public-profile-joined">Joined {joinedLabel}</span>}
            <span className="public-profile-post-count">Total Posts: {totalPosts}</span>
          </div>
          {profile.is_active === false && (
            <div className="public-profile-warning">
              This account is inactive.
            </div>
          )}
          {profile.bio && <p className="public-profile-bio">{profile.bio}</p>}
        </div>
      </section>

      <section className="public-profile-content">
        <h2 className="public-profile-section-title">Posts by {profile.username}</h2>
        {posts.length === 0 && !postsLoading ? (
          <p className="public-profile-empty">This user hasn't created any posts yet.</p>
        ) : (
          <PostList posts={posts} loading={postsLoading} />
        )}
      </section>
    </main>
  );
}

export default PublicProfilePage;
