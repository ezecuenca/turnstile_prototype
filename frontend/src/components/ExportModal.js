import React, { useState } from 'react';
import './ExportModal.css';

function ExportModal({ isOpen, onClose, onExport }) {
  const [isLoading, setIsLoading] = useState(false);
  const [selectedExportType, setSelectedExportType] = useState('attendance');

  const handleExport = async (exportType) => {
    setIsLoading(true);
    try {
      await onExport(exportType);
      onClose(); // Close modal after successful export
    } catch (error) {
      console.error('Export failed:', error);
      alert('Export failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleConfirmExport = () => {
    if (selectedExportType) {
      handleExport(selectedExportType);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="export-modal-overlay">
      <div className="export-modal">
        <div className="export-modal-header">
          <h2>📄 Export Audit Log</h2>
          <button className="close-btn" onClick={onClose} disabled={isLoading}>
            <i className="fas fa-times"></i>
          </button>
        </div>

        <div className="export-modal-content">
          <p className="export-description">
            Choose what data you want to export as PDF:
          </p>

          <div className="export-options">
            <div className="export-option">
              <input
                type="radio"
                id="attendance"
                name="exportType"
                value="attendance"
                checked={selectedExportType === 'attendance'}
                onChange={(e) => setSelectedExportType(e.target.value)}
                disabled={isLoading}
              />
              <label htmlFor="attendance" className="export-label">
                <div className="export-option-content">
                  <i className="fas fa-clipboard-list export-icon"></i>
                  <div className="export-option-text">
                    <span className="export-title">Attendance Logs</span>
                    <span className="export-description-text">Export all attendance records as PDF with professional formatting</span>
                  </div>
                </div>
              </label>
            </div>

            <div className="export-option">
              <input
                type="radio"
                id="failed-scans"
                name="exportType"
                value="failed-scans"
                checked={selectedExportType === 'failed-scans'}
                onChange={(e) => setSelectedExportType(e.target.value)}
                disabled={isLoading}
              />
              <label htmlFor="failed-scans" className="export-label">
                <div className="export-option-content">
                  <i className="fas fa-times-circle export-icon"></i>
                  <div className="export-option-text">
                    <span className="export-title">Failed Scans</span>
                    <span className="export-description-text">Export all failed scan attempts as PDF with detailed failure analysis</span>
                  </div>
                </div>
              </label>
            </div>

            <div className="export-option">
              <input
                type="radio"
                id="both"
                name="exportType"
                value="both"
                checked={selectedExportType === 'both'}
                onChange={(e) => setSelectedExportType(e.target.value)}
                disabled={isLoading}
              />
              <label htmlFor="both" className="export-label">
                <div className="export-option-content">
                  <i className="fas fa-download export-icon"></i>
                  <div className="export-option-text">
                    <span className="export-title">Both (Combined)</span>
                    <span className="export-description-text">Export complete audit report as PDF with both sections</span>
                  </div>
                </div>
              </label>
            </div>
          </div>
        </div>

        <div className="export-modal-footer">
          <button 
            className="cancel-btn" 
            onClick={onClose}
            disabled={isLoading}
          >
            Cancel
          </button>
          <button 
            className="export-btn" 
            onClick={handleConfirmExport}
            disabled={isLoading || !selectedExportType}
          >
            {isLoading ? (
              <>
                <i className="fas fa-spinner fa-spin"></i>
                Exporting...
              </>
            ) : (
              <>
                <i className="fas fa-download"></i>
                Export
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ExportModal;
