import './Avatar.css';

function Avatar({ name = 'U', src, size = 'md' }) {
  const initial = name?.[0]?.toUpperCase() || 'U';

  if (src) {
    return <img className={`avatar avatar--${size}`} src={src} alt={name} />;
  }

  return <span className={`avatar avatar--${size}`}>{initial}</span>;
}

export default Avatar;
