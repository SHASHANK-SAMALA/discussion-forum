import './Input.css';

function Input({
  label,
  name,
  type = 'text',
  value,
  onChange,
  error,
  placeholder,
  icon,
  required = false,
  rightElement,
}) {
  return (
    <label className="input-wrapper">
      {label ? <span className="input-label">{label}</span> : null}
      <span className={`input-control ${error ? 'has-error' : ''}`}>
        {icon ? <span className="input-icon">{icon}</span> : null}
        <input
          name={name}
          type={type}
          value={value}
          onChange={onChange}
          placeholder={placeholder}
          required={required}
          className="input-field"
        />
        {rightElement ? <span className="input-right">{rightElement}</span> : null}
      </span>
      {error ? <span className="input-error">{error}</span> : null}
    </label>
  );
}

export default Input;
