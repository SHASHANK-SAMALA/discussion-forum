import RegisterForm from '../components/auth/RegisterForm';
import './RegisterPage.css';

function RegisterPage() {
  return (
    <main className="auth-page">
      <section className="auth-card">
        <p className="auth-eyebrow">Join the discussion</p>
        <h1 className="auth-title">Create ThreadHub account</h1>
        <p className="auth-subtitle">Create your account</p>
        <RegisterForm />
      </section>
    </main>
  );
}

export default RegisterPage;
