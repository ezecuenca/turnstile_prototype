// FILE: src/components/ConfirmationModal.js

import React from 'react';
import './ConfirmationModal.css';

function ConfirmationModal({ isOpen, onConfirm, onCancel, title, message, confirmText, cancelText, isLoading }) {
  if (!isOpen) return null;

  return (
    <div className="confirmation-modal-overlay">
      <div className="confirmation-modal">
        <div className="confirmation-modal-header">
          <h3>{title}</h3>
        </div>
        
        <div className="confirmation-modal-content">
          <div className="confirmation-icon">
            <i className="fas fa-question-circle"></i>
          </div>
          <p>{message}</p>
        </div>
        
        <div className="confirmation-modal-footer">
          <button 
            className="cancel-btn" 
            onClick={onCancel}
            disabled={isLoading}
          >
            {cancelText}
          </button>
          <button 
            className="confirm-btn" 
            onClick={onConfirm}
            disabled={isLoading}
          >
            {isLoading ? (
              <>
                <i className="fas fa-spinner fa-spin"></i>
                Updating...
              </>
            ) : (
              confirmText
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ConfirmationModal;
