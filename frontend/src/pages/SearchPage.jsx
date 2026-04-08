import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { searchPosts } from '../api/forum.api';
import { suggestUsers } from '../api/auth.api';
import SearchBar from '../components/search/SearchBar';
import SearchResults from '../components/search/SearchResults';
import './SearchPage.css';

function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQ = searchParams.get('q') || '';
  const [query, setQuery] = useState(initialQ);
  const [results, setResults] = useState({ posts: [], users: [] });
  const [error, setError] = useState('');

  const handleSearch = async (nextQuery) => {
    const trimmed = (nextQuery || '').trim();
    setError('');
    try {
      if (!trimmed) {
        setResults({ posts: [], users: [] });
        setSearchParams({});
        return;
      }
      setSearchParams({ q: trimmed });
      const [postResp, userResp] = await Promise.all([
        searchPosts({ q: trimmed }),
        suggestUsers({ q: trimmed, limit: 10 }),
      ]);
      setResults({ posts: postResp?.items || [], users: userResp || [] });
    } catch (requestError) {
      setError(requestError?.response?.data?.message || 'Search failed');
    }
  };

  useEffect(() => {
    const q = (searchParams.get('q') || '').trim();
    setQuery(q);
    setError('');
    if (!q) {
      setResults({ posts: [], users: [] });
      return;
    }

    const run = async () => {
      try {
        const [postResp, userResp] = await Promise.all([
          searchPosts({ q }),
          suggestUsers({ q, limit: 10 }),
        ]);
        setResults({ posts: postResp?.items || [], users: userResp || [] });
      } catch (requestError) {
        setError(requestError?.response?.data?.message || 'Search failed');
      }
    };
    void run();
  }, [searchParams]);

  return (
    <main className="search-page">
      <header className="search-head">
        <h1 className="search-title">Search discussions and members</h1>
        <p className="search-subtitle">Find posts by title, content, or tags, and discover members.</p>
      </header>
      <SearchBar value={query} onChange={(e) => setQuery(e.target.value)} onSearch={handleSearch} />
      {error ? <p className="search-error">{error}</p> : null}
      <SearchResults results={results} />
    </main>
  );
}

export default SearchPage;

