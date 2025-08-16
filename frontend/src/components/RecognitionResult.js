import React from 'react';
import './RecognitionResult.css'; // Import the dedicated stylesheet

function RecognitionResult({ recognition }) {
  if (!recognition) {
    return null; // Don't render anything if there is no recognition
  }

  return (
    <>
      <div className="result-status success">SUCCESSFUL</div>
      <div className="student-box">
        <img src={`http://localhost:8000${recognition.image_path}`} alt="Student Photo" />
        <p className="name">{recognition.full_name}</p>
         <p className="department">{recognition.department}</p>
        <p className="id-no">ID No: {recognition.id_no}</p>
        <p className="success-text">SUCCESS</p>
        <p className="time">{new Date().toLocaleTimeString()}</p>
      </div>
    </>
  );
}

export default RecognitionResult;