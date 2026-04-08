import { createPortal } from 'react-dom';
import { useEffect } from 'react';

import { useUiStore } from '../../store/ui.store';
import './Toast.css';

function ToastItem({ toast, onClose }) {
  useEffect(() => {
    const timer = window.setTimeout(() => {
      onClose(toast.id);
    }, 4000);

    return () => window.clearTimeout(timer);
  }, [toast.id, onClose]);

  return (
    <div className={`toast toast--${toast.type}`}>
      <div>
        <strong className="toast-title">{toast.title || toast.type}</strong>
        <p className="toast-message">{toast.message}</p>
      </div>
      <button className="toast-close" onClick={() => onClose(toast.id)}>
        ×
      </button>
    </div>
  );
}

function Toast() {
  const toasts = useUiStore((state) => state.toasts);
  const removeToast = useUiStore((state) => state.removeToast);

  if (!toasts.length) {
    return null;
  }

  return createPortal(
    <div className="toast-container">
      {toasts.map((toast) => (
        <ToastItem key={toast.id} toast={toast} onClose={removeToast} />
      ))}
    </div>,
    document.body
  );
}

export default Toast;
