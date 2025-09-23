// FILE: src/components/AuditRetentionModal.js

import React, { useState, useEffect } from 'react';
import './AuditRetentionModal.css';
import ConfirmationModal from './ConfirmationModal';

function AuditRetentionModal({ isOpen, onClose }) {
  const [retentionInfo, setRetentionInfo] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [newRetentionDays, setNewRetentionDays] = useState('');
  const [isUpdating, setIsUpdating] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchRetentionInfo();
    }
  }, [isOpen]);

  useEffect(() => {
    if (retentionInfo && !isEditing) {
      setNewRetentionDays(retentionInfo.retention_period_days.toString());
    }
  }, [retentionInfo, isEditing]);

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

  const handleUpdateRetention = async () => {
    const days = parseInt(newRetentionDays);
    if (isNaN(days) || days < 1 || days > 365) {
      setShowConfirmModal(false);
      alert('Please enter a valid number between 1 and 365 days');
      return;
    }

    setIsUpdating(true);
    try {
      const formData = new FormData();
      formData.append('days', days.toString());

      const response = await fetch('http://localhost:8000/retention-config', {
        method: 'POST',
        body: formData
      });

      if (response.ok) {
        const result = await response.json();
        if (result.success) {
          setShowConfirmModal(false);
          setIsEditing(false);
          fetchRetentionInfo(); // Refresh the data
        } else {
          setShowConfirmModal(false);
          alert(`Error: ${result.error}`);
        }
      } else {
        setShowConfirmModal(false);
        alert('Failed to update retention period');
      }
    } catch (error) {
      console.error('Error updating retention period:', error);
      setShowConfirmModal(false);
      alert('Error updating retention period');
    } finally {
      setIsUpdating(false);
    }
  };

  const handleSaveClick = () => {
    const days = parseInt(newRetentionDays);
    if (isNaN(days) || days < 1 || days > 365) {
      alert('Please enter a valid number between 1 and 365 days');
      return;
    }
    setShowConfirmModal(true);
  };

  const handleConfirmCancel = () => {
    setShowConfirmModal(false);
  };

  const handleEditClick = () => {
    setIsEditing(true);
    setNewRetentionDays(retentionInfo.retention_period_days.toString());
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setNewRetentionDays(retentionInfo.retention_period_days.toString());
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
          <h2>📋 Audit Log Retention Policy</h2>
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
                    {isEditing ? (
                      <div className="edit-retention">
                        <input
                          type="number"
                          min="1"
                          max="365"
                          value={newRetentionDays}
                          onChange={(e) => setNewRetentionDays(e.target.value)}
                          className="retention-input"
                        />
                        <span className="days-text">days</span>
                      </div>
                    ) : (
                      <span className="value">
                        {retentionInfo.retention_period_days} days
                        <button className="edit-btn" onClick={handleEditClick}>
                          <i className="fas fa-edit"></i>
                        </button>
                      </span>
                    )}
                  </div>
                  {isEditing && (
                    <div className="edit-actions">
                      <button 
                        className="save-btn" 
                        onClick={handleSaveClick}
                        disabled={isUpdating}
                      >
                        {isUpdating ? 'Updating...' : 'Save Changes'}
                      </button>
                      <button className="cancel-btn" onClick={handleCancelEdit}>
                        Cancel
                      </button>
                    </div>
                  )}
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

      {/* Confirmation Modal */}
      <ConfirmationModal
        isOpen={showConfirmModal}
        onConfirm={handleUpdateRetention}
        onCancel={handleConfirmCancel}
        title="Confirm Retention Period Change"
        message={`Are you sure you want to change the retention period to ${newRetentionDays} days? This will affect all future log cleanup operations.`}
        confirmText="Update"
        cancelText="Cancel"
        isLoading={isUpdating}
      />
    </div>
  );
}

export default AuditRetentionModal;
