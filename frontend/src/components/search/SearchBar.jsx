import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { suggestUsers } from '../../api/auth.api';
import { searchPosts } from '../../api/forum.api';
import './SearchBar.css';

function SearchBar({ value, onChange, onSearch, placeholder = 'Search discussions…' }) {
  const [internalValue, setInternalValue] = useState('');
  const isControlled = typeof value === 'string';
  const inputValue = isControlled ? value : internalValue;
  
  const [suggestions, setSuggestions] = useState({ users: [], posts: [] });
  const [showSuggestions, setShowSuggestions] = useState(false);
  const containerRef = useRef(null);
  const navigate = useNavigate();

  // Handle clicking outside to close
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Fetch suggestions
  useEffect(() => {
    const query = inputValue?.trim() || '';
    if (!query || query.length < 2) {
      setSuggestions({ users: [], posts: [] });
      return;
    }

    const timer = setTimeout(async () => {
      try {
        const [usersRes, postsRes] = await Promise.all([
          suggestUsers({ q: query, limit: 3 }),
          searchPosts({ q: query, per_page: 3 })
        ]);
        setSuggestions({
          users: usersRes || [],
          posts: postsRes?.items || []
        });
      } catch (err) {
        // ignore err
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [inputValue]);

  const handleChange = (event) => {
    if (onChange) {
      onChange(event);
    }
    if (!isControlled) {
      setInternalValue(event.target.value);
    }
    setShowSuggestions(true);
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    setShowSuggestions(false);
    if (onSearch) {
      onSearch(inputValue.trim());
    }
  };

  const handleSelectUser = (username) => {
    setShowSuggestions(false);
    setInternalValue('');
    navigate(`/user/${username}`);
  };

  const handleSelectPost = (postId) => {
    setShowSuggestions(false);
    setInternalValue('');
    navigate(`/posts/${postId}`);
  };

  return (
    <div className="search-bar-container" ref={containerRef}>
      <form className="search-bar" onSubmit={handleSubmit}>
        <input 
          value={inputValue} 
          onChange={handleChange} 
          onFocus={() => setShowSuggestions(true)}
          placeholder={placeholder} 
          className="search-input" 
        />
      </form>

      {showSuggestions && (suggestions.users.length > 0 || suggestions.posts.length > 0) && (
        <div className="search-suggestions">
          {suggestions.users.length > 0 && (
            <div className="suggestion-group">
              <span className="suggestion-group-title">Users</span>
              {suggestions.users.map(u => (
                <button 
                  key={u.id} 
                  type="button" 
                  className="suggestion-item" 
                  onClick={() => handleSelectUser(u.username)}
                >
                  <span className="suggestion-icon">@</span>
                  <div className="suggestion-item-text">
                     <strong>{u.username}</strong>
                  </div>
                </button>
              ))}
            </div>
          )}
          {suggestions.posts.length > 0 && (
            <div className="suggestion-group">
              <span className="suggestion-group-title">Discussions</span>
              {suggestions.posts.map(p => (
                <button 
                  key={p.id} 
                  type="button" 
                  className="suggestion-item" 
                  onClick={() => handleSelectPost(p.thread_id || p.id)}
                >
                  <span className="suggestion-icon">#</span>
                  <div className="suggestion-item-text">
                     <strong>{p.title}</strong>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default SearchBar;
