import { Link } from 'react-router-dom';
import Avatar from '../ui/Avatar';
import './SearchResults.css';

function SearchResults({ results = { posts: [], users: [] } }) {
  const { posts = [], users = [] } = results;

  if (!posts.length && !users.length) {
    return <p className="search-results-empty">No results yet.</p>;
  }

  return (
    <div className="search-results-container">
      {users.length > 0 && (
        <section className="search-results-section">
          <h2 className="search-results-heading">Members</h2>
          <ul className="search-results-users">
            {users.map((user) => (
              <li key={user.id} className="search-results-user-item">
                <Link to={`/user/${user.username}`} className="search-results-user-link">
                  <Avatar name={user.name || user.username} src={user.avatar_url} size="sm" />
                  <span className="search-user-name">{user.name || user.username}</span>
                  <span className="search-user-handle">@{user.username}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {posts.length > 0 && (
        <section className="search-results-section">
          <h2 className="search-results-heading">Discussions</h2>
          <ul className="search-results-list">
            {posts.map((item) => (
              <li key={item.id} className="search-results-item">
                <Link to={`/posts/${item.thread_id || item.id}`}>{item.title}</Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

export default SearchResults;

