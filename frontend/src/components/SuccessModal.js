// FILE: src/components/SuccessModal.js

import React from 'react';
import './SuccessModal.css';

function SuccessModal({ isOpen, onClose, title, message }) {
  if (!isOpen) return null;

  return (
    <div className="success-modal-overlay" onClick={onClose}>
      <div className="success-modal" onClick={(e) => e.stopPropagation()}>
        <div className="success-modal-header">
          <h3>{title || 'Success'}</h3>
        </div>
        
        <div className="success-modal-content">
          <div className="success-icon">
            <i className="fas fa-check-circle"></i>
          </div>
          <p>{message}</p>
        </div>
        
        <div className="success-modal-footer">
          <button 
            className="success-ok-btn" 
            onClick={onClose}
          >
            OK
          </button>
        </div>
      </div>
    </div>
  );
}

export default SuccessModal;

