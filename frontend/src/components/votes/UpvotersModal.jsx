import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getUpvoters } from '../../api/forum.api';
import Avatar from '../ui/Avatar';
import './UpvotersModal.css';

function UpvotersModal({ targetType, targetId, isOpen, onClose }) {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isOpen) return;
    const fetchUsers = async () => {
      setLoading(true);
      try {
        const { users: fetchedUsers } = await getUpvoters(targetType, targetId);
        setUsers(Array.isArray(fetchedUsers) ? fetchedUsers : []);
      } catch (err) {
        setUsers([]);
      } finally {
        setLoading(false);
      }
    };
    fetchUsers();
  }, [isOpen, targetType, targetId]);

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content upvoters-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Liked by</h2>
          <button type="button" className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <div className="upvoters-list">
          {loading ? (
             <div className="upvoters-empty">Loading...</div>
          ) : users.length === 0 ? (
             <div className="upvoters-empty">No one has liked this yet.</div>
          ) : (
             users.map(u => (
               <Link key={u.id} to={`/user/${u.username}`} className="upvoter-item" onClick={onClose}>
                 <Avatar name={u.username} size="md" />
                 <div className="upvoter-info">
                   <strong>{u.username}</strong>
                   <span>{u.name || ''}</span>
                 </div>
               </Link>
             ))
          )}
        </div>
      </div>
    </div>
  );
}

export default UpvotersModal;
