import Spinner from './Spinner';
import './Button.css';

function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  onClick,
  children,
  type = 'button',
}) {
  const isDisabled = disabled || loading;

  return (
    <button
      type={type}
      className={`button button--${variant} button--${size} ${loading ? 'is-loading' : ''}`}
      onClick={onClick}
      disabled={isDisabled}
    >
      {loading ? <Spinner size="sm" /> : children}
    </button>
  );
}

export default Button;
