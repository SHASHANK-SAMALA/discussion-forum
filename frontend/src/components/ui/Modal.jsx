import { createPortal } from 'react-dom';

import Button from './Button';
import './Modal.css';

function Modal({ isOpen, title, children, onClose }) {
  if (!isOpen) {
    return null;
  }

  return createPortal(
    <div className="modal-overlay" role="dialog" aria-modal="true">
      <div className="modal-card">
        <div className="modal-header">
          <h3 className="modal-title">{title}</h3>
          <Button variant="ghost" size="sm" onClick={onClose}>
            ×
          </Button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>,
    document.body
  );
}

export default Modal;
