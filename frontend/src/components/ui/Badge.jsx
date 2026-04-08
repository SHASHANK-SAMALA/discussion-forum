import './Badge.css';

function Badge({ role = 'member' }) {
  return <span className={`badge badge--${role}`}>{role}</span>;
}

export default Badge;
