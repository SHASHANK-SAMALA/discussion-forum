import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { register } from '../../api/auth.api';
import { useUiStore } from '../../store/ui.store';
import Button from '../ui/Button';
import Input from '../ui/Input';
import './RegisterForm.css';

function RegisterForm() {
  const navigate = useNavigate();
  const addToast = useUiStore((state) => state.addToast);

  const [form, setForm] = useState({ username: '', email: '', password: '', confirmPassword: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const update = (key, value) => setForm((current) => ({ ...current, [key]: value }));

  const validate = () => {
    if (!/^[a-zA-Z0-9_]{3,20}$/.test(form.username)) {
      return 'Username must be 3-20 chars with letters, numbers, underscore.';
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
      return 'Please provide a valid email address.';
    }

    if (form.password.length < 8) {
      return 'Password must be at least 8 characters.';
    }

    if (form.password !== form.confirmPassword) {
      return 'Password and confirm password must match.';
    }

    return '';
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    const validationError = validate();
    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    setError('');

    try {
      await register({ username: form.username, email: form.email, password: form.password });
      addToast({ type: 'success', message: 'Account created! Please log in.' });
      navigate('/login');
    } catch (apiError) {
      setError(apiError?.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className={`register-form ${error ? 'has-error' : ''}`} onSubmit={onSubmit}>
      <Input
        label="Username"
        name="username"
        value={form.username}
        onChange={(e) => update('username', e.target.value)}
        required
      />
      <Input
        label="Email"
        name="email"
        type="email"
        value={form.email}
        onChange={(e) => update('email', e.target.value)}
        required
      />
      <Input
        label="Password"
        name="password"
        type="password"
        value={form.password}
        onChange={(e) => update('password', e.target.value)}
        required
      />
      <Input
        label="Confirm password"
        name="confirmPassword"
        type="password"
        value={form.confirmPassword}
        onChange={(e) => update('confirmPassword', e.target.value)}
        required
        error={error}
      />

      <Button type="submit" loading={loading}>
        Create account
      </Button>

      {error ? <p className="auth-form-error">{error}</p> : null}

      <p className="auth-switch">
        Already have an account? <Link to="/login">Login</Link>
      </p>
    </form>
  );
}

export default RegisterForm;
