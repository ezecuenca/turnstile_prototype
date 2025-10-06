import React, { useState, useEffect } from 'react';
import './PDFPreviewModal.css';

function PDFPreviewModal({ isOpen, onClose, pdfBlob, filename }) {
  const [pdfUrl, setPdfUrl] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (isOpen && pdfBlob) {
      setIsLoading(true);
      const url = URL.createObjectURL(pdfBlob);
      setPdfUrl(url);
      setIsLoading(false);
    }

    // Cleanup function
    return () => {
      if (pdfUrl) {
        URL.revokeObjectURL(pdfUrl);
      }
    };
  }, [isOpen, pdfBlob]);

  const handleClose = () => {
    if (pdfUrl) {
      URL.revokeObjectURL(pdfUrl);
      setPdfUrl(null);
    }
    onClose();
  };

  const handlePrint = () => {
    if (pdfUrl) {
      const printWindow = window.open(pdfUrl, '_blank');
      if (printWindow) {
        printWindow.onload = () => {
          printWindow.print();
        };
      }
    }
  };

  const handleDownload = () => {
    if (pdfUrl) {
      const a = document.createElement('a');
      a.href = pdfUrl;
      a.download = filename || 'audit_report.pdf';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="pdf-preview-modal-overlay">
      <div className="pdf-preview-modal">
        <div className="pdf-preview-modal-header">
          <h2>📄 PDF Preview</h2>
          <button className="close-btn" onClick={handleClose}>
            <i className="fas fa-times"></i>
          </button>
        </div>

        <div className="pdf-preview-modal-content">
          {isLoading ? (
            <div className="loading-container">
              <i className="fas fa-spinner fa-spin"></i>
              <p>Loading PDF...</p>
            </div>
          ) : (
            <div className="pdf-container">
              <iframe
                src={`${pdfUrl}#toolbar=0&navpanes=0&scrollbar=0&page=1&view=FitH`}
                title="PDF Preview"
                className="pdf-iframe"
                type="application/pdf"
              />
            </div>
          )}
        </div>

        <div className="pdf-preview-modal-footer">
          <button className="secondary-btn" onClick={handleDownload}>
            <i className="fas fa-download"></i>
            Download
          </button>
          <button className="primary-btn" onClick={handlePrint}>
            <i className="fas fa-print"></i>
            Print
          </button>
        </div>
      </div>
    </div>
  );
}

export default PDFPreviewModal;
