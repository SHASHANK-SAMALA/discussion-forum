import { useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import Avatar from '../ui/Avatar';
import './UpvotersTooltip.css';

function UpvotersTooltip({ upvoters = [], children }) {
  const [showTooltip, setShowTooltip] = useState(false);
  const hideTimeoutRef = useRef(null);

  const handleMouseEnter = () => {
    if (hideTimeoutRef.current) {
      clearTimeout(hideTimeoutRef.current);
      hideTimeoutRef.current = null;
    }
    setShowTooltip(true);
  };

  const handleMouseLeave = () => {
    hideTimeoutRef.current = setTimeout(() => {
      setShowTooltip(false);
    }, 150); // Small delay to allow moving to tooltip
  };

  const handleTooltipMouseEnter = () => {
    if (hideTimeoutRef.current) {
      clearTimeout(hideTimeoutRef.current);
      hideTimeoutRef.current = null;
    }
  };

  const handleTooltipMouseLeave = () => {
    hideTimeoutRef.current = setTimeout(() => {
      setShowTooltip(false);
    }, 150);
  };

  return (
    <div className="upvoters-tooltip-wrapper">
      <div
        className="upvoters-trigger"
        onMouseEnter={handleMouseEnter}
        onMouseLeave={handleMouseLeave}
      >
        {children}
      </div>
      {showTooltip && upvoters.length > 0 && (
        <div
          className="upvoters-tooltip"
          onMouseEnter={handleTooltipMouseEnter}
          onMouseLeave={handleTooltipMouseLeave}
        >
          <div className="upvoters-tooltip-header">
            Liked by
          </div>
          <div className="upvoters-tooltip-list">
            {upvoters.map((user) => (
              <Link
                key={user.id}
                to={`/user/${user.username}`}
                className="upvoters-tooltip-item"
                onClick={() => setShowTooltip(false)}
              >
                <Avatar name={user.username} size="sm" />
                <span className="upvoters-tooltip-username">{user.username}</span>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default UpvotersTooltip;