import { useMemo, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

import { login, me } from '../../api/auth.api';
import { useAuthStore } from '../../store/auth.store';
import Button from '../ui/Button';
import Input from '../ui/Input';
import './LoginForm.css';

function EyeIcon({ open }) {
  if (open) {
    return (
      <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">
        <path d="M2 8s2.4-4 6-4 6 4 6 4-2.4 4-6 4-6-4-6-4z" fill="currentColor" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">
      <path d="M2 8s2.4-4 6-4 6 4 6 4-2.4 4-6 4-6-4-6-4z" fill="currentColor" />
      <path d="M3 13 13 3" stroke="currentColor" strokeWidth="1" />
    </svg>
  );
}

function LoginForm() {
  const navigate = useNavigate();
  const location = useLocation();
  const loginSuccess = useAuthStore((state) => state.loginSuccess);
  const setToken = useAuthStore((state) => state.setToken);
  const setUser = useAuthStore((state) => state.setUser);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const returnPath = useMemo(() => {
    const query = new URLSearchParams(location.search);
    return query.get('return') || '/';
  }, [location.search]);

  const onSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const tokenResponse = await login({ email, password });
      setToken(tokenResponse.access_token);
      const user = await me();
      setUser(user);
      loginSuccess(tokenResponse.access_token, user);
      navigate(returnPath, { replace: true });
    } catch (apiError) {
      const message = apiError?.response?.data?.detail || 'Invalid credentials';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className={`login-form ${error ? 'has-error' : ''}`} onSubmit={onSubmit}>
      <Input label="Email" name="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <Input
        label="Password"
        name="password"
        type={showPassword ? 'text' : 'password'}
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
        error={error}
        rightElement={
          <button type="button" className="toggle-password" onClick={() => setShowPassword((value) => !value)}>
            <EyeIcon open={showPassword} />
          </button>
        }
      />

      <Button type="submit" loading={loading}>
        Login
      </Button>

      {error ? <p className="auth-form-error">{error}</p> : null}

      <p className="auth-switch">
        Don&apos;t have an account? <Link to="/register">Register</Link>
      </p>
    </form>
  );
}

export default LoginForm;
