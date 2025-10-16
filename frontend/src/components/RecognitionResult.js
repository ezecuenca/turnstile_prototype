import React from 'react';
import './RecognitionResult.css'; // Import the dedicated stylesheet

function RecognitionResult({ recognition }) {
  if (!recognition) {
    return null; // Don't render anything if there is no recognition
  }
  

  // Determine if this is a success or failure case
  const isSuccess = recognition.status === 'TIME IN' || 
                    recognition.status === 'TIME OUT' || 
                    recognition.status === 'ALREADY COMPLETED';
  const isFailed = recognition.status === 'FAILED';
  
  // Check if the image is the university logo (for failed scans with no person)
  const isLogoImage = recognition.image_path && recognition.image_path.includes('urioslogo.jpg');

  return (
    <>
      <div className={`result-status ${isSuccess ? 'success' : 'failed'}`}>
        {isSuccess ? 'SUCCESSFUL' : 'ACCESS DENIED'}
      </div>
      <div className="student-box">
        <img 
          src={`http://localhost:8000${recognition.image_path}`} 
          alt="Student Photo"
          className={isLogoImage ? 'logo-placeholder' : ''}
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