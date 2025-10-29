import React from 'react';
import './RecognitionResult.css'; // Import the dedicated stylesheet

function RecognitionResult({ recognition }) {
  if (!recognition) {
    return null; // Don't render anything if there is no recognition
  }
  

  // Determine if this is a success or failure case
  const isSuccess = recognition.status === 'TIME IN' || 
                    recognition.status === 'TIME OUT' || 
                    recognition.status === 'ALREADY COMPLETED' ||
                    recognition.status === 'SUCCESS';
  const isFailed = recognition.status === 'FAILED' || 
                   recognition.failure_reason;
  
  // Check if the image is the university logo (for failed scans with no person)
  const isLogoImage = recognition.image_path && recognition.image_path.includes('urioslogo.jpg');

  // Construct proper image URL
  const getImageUrl = () => {
    if (!recognition.image_path) return '';
    
    // If path already starts with /, use it directly
    if (recognition.image_path.startsWith('/')) {
      return `http://localhost:8000${recognition.image_path}`;
    }
    
    // If path starts with 'static/', add leading slash
    if (recognition.image_path.startsWith('static/')) {
      return `http://localhost:8000/${recognition.image_path}`;
    }
    
    // Otherwise, assume it's in static/images/
    return `http://localhost:8000/static/images/${recognition.image_path}`;
  };

  return (
    <>
      <div className={`result-status ${isSuccess ? 'success' : 'failed'}`}>
        {isSuccess ? 'SUCCESSFUL' : 'ACCESS DENIED'}
      </div>
      <div className="student-box">
        <img 
          src={getImageUrl()} 
          alt="Student Photo"
          className={isLogoImage ? 'logo-placeholder' : ''}
          onError={(e) => {
            console.error('Failed to load image:', recognition.image_path);
            console.log('Attempted URL:', getImageUrl());
            // Fallback to placeholder if image fails to load
            e.target.style.display = 'none';
          }}
        />
        <p className="name">{recognition.full_name}</p>
        <p className="department">{recognition.department}</p>
        <p className="id-no">ID No: {recognition.id_no}</p>
        <p className={`${isSuccess ? 'success-text' : 'failed-text'}`}>
          {isSuccess ? (recognition.status === 'ALREADY COMPLETED' ? 'ALREADY COMPLETED TODAY' : 'SUCCESS') : 'FAILED'}
        </p>
        {isFailed && recognition.failure_reason && (
          <p className="failure-reason">{recognition.failure_reason}</p>
        )}
        <p className="time">{recognition.log_time || new Date().toLocaleTimeString()}</p>
        {recognition.isRFIDMode && recognition.rfid_uid && (
          <div className="rfid-info">
            <p className="rfid-uid">🆔 RFID: {recognition.rfid_uid}</p>
            <p className="rfid-mode">RFID + Face Recognition</p>
          </div>
        )}
      </div>
    </>
  );
}

export default RecognitionResult;