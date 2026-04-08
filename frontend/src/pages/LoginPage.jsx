import LoginForm from '../components/auth/LoginForm';
import './LoginPage.css';

function LoginPage() {
  return (
    <main className="auth-page">
      <section className="auth-card">
        <p className="auth-eyebrow">Welcome back</p>
        <h1 className="auth-title">ThreadHub</h1>
        <p className="auth-subtitle">Sign in to continue</p>
        <LoginForm />
      </section>
    </main>
  );
}

export default LoginPage;
