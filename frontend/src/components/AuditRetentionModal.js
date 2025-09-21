// FILE: src/components/AuditRetentionModal.js

import React, { useState, useEffect } from 'react';
import './AuditRetentionModal.css';

function AuditRetentionModal({ isOpen, onClose }) {
  const [retentionInfo, setRetentionInfo] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchRetentionInfo();
    }
  }, [isOpen]);

  const fetchRetentionInfo = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/audit-retention');
      if (response.ok) {
        const data = await response.json();
        setRetentionInfo(data);
      } else {
        console.error('Failed to fetch retention info');
      }
    } catch (error) {
      console.error('Error fetching retention info:', error);
    } finally {
      setIsLoading(false);
    }
  };


  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (!isOpen) return null;

  return (
    <div className="audit-retention-modal-overlay">
      <div className="audit-retention-modal">
        <div className="audit-retention-modal-header">
          <h2>📋 Audit Log Retention (30-Day Policy)</h2>
          <button className="close-btn" onClick={onClose}>
            <i className="fas fa-times"></i>
          </button>
        </div>

        <div className="audit-retention-modal-content">
          {isLoading ? (
            <div className="loading-state">
              <i className="fas fa-spinner fa-spin"></i>
              <p>Loading retention information...</p>
            </div>
          ) : retentionInfo ? (
            <>
              {/* Policy Information */}
              <div className="retention-policy">
                <h3>📅 Retention Policy</h3>
                <div className="policy-details">
                  <div className="policy-item">
                    <span className="label">Retention Period:</span>
                    <span className="value">{retentionInfo.retention_period_days} days</span>
                  </div>
                  <div className="policy-item">
                    <span className="label">Current Date:</span>
                    <span className="value">{formatDate(retentionInfo.current_date)}</span>
                  </div>
                  <div className="policy-item">
                    <span className="label">Cutoff Date:</span>
                    <span className="value cutoff-date">{formatDate(retentionInfo.retention_cutoff_date)}</span>
                  </div>
                </div>
              </div>

            </>
          ) : (
            <div className="error-state">
              <i className="fas fa-exclamation-circle"></i>
              <p>Failed to load retention information</p>
            </div>
          )}
        </div>

        <div className="audit-retention-modal-footer">
          <button className="close-modal-btn" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

export default AuditRetentionModal;
