// FILE: src/components/AnalyticsDashboard.js (DEFINITIVE VERSION - FINAL FIX)

import React, { useState, useEffect, useRef } from 'react';
import StatCard from './StatCard';
import RecognitionResult from './RecognitionResult';
import './AnalyticsDashboard.css';

function AnalyticsDashboard({ stats, recognition, dateTime, onStatsUpdate }) {
  // Face Recognition Test States
  const [users, setUsers] = useState([]);
  const [selectedUserId, setSelectedUserId] = useState('');
  const [isCapturing, setIsCapturing] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showTestSection, setShowTestSection] = useState(false);
  const [localStats, setLocalStats] = useState(stats);
  
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const captureIntervalRef = useRef(null);

  // Fetch available users from the database
  useEffect(() => {
    fetchUsers();
    fetchCurrentStats();
  }, []);

  // Update local stats when props change
  useEffect(() => {
    setLocalStats(stats);
  }, [stats]);

  const fetchUsers = async () => {
    try {
      const response = await fetch('http://localhost:8000/get_users');
      if (response.ok) {
        const userData = await response.json();
        setUsers(userData);
      } else {
        setError('Failed to fetch users from database');
      }
    } catch (err) {
      setError('Error connecting to server');
      console.error('Error fetching users:', err);
    }
  };

  const fetchCurrentStats = async () => {
    try {
      // Calculate stats from today's attendance logs
      const today = new Date().toISOString().split('T')[0];
      const response = await fetch(`http://localhost:8000/get_attendance_stats?date=${today}`);
      if (response.ok) {
        const statsData = await response.json();
        setLocalStats(statsData);
        if (onStatsUpdate) {
          onStatsUpdate(statsData);
        }
      }
    } catch (err) {
      console.error('Error fetching stats:', err);
    }
  };

  const startCamera = async () => {
    if (!selectedUserId) {
      setError('Please select a user ID first');
      return;
    }

    setError(null); // Clear previous errors
    setTestResult(null); // Clear previous test results
    setIsLoading(true);

    try {
      console.log('Requesting camera access...');
      
      // Check if getUserMedia is supported
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Camera not supported in this browser');
      }

      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: 640, 
          height: 480,
          facingMode: 'user'
        } 
      });
      
      console.log('Camera access granted, setting up video...');
      
      // Set capturing state first to render the video element
      setIsCapturing(true);
      streamRef.current = stream;
      
      // Wait for the video element to be rendered
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          
          // Wait for video to load before starting capture
          videoRef.current.onloadedmetadata = () => {
            console.log('Video loaded, starting auto-capture...');
            startAutoCapture();
          };
        } else {
          console.error('Video element still not found after timeout');
          setError('Failed to initialize video element');
          setIsCapturing(false);
        }
      }, 100); // Small delay to ensure video element is rendered
      
    } catch (err) {
      console.error('Camera error details:', err);
      
      let errorMessage = 'Could not access camera. ';
      
      if (err.name === 'NotAllowedError') {
        errorMessage += 'Camera permission denied. Please allow camera access and try again.';
      } else if (err.name === 'NotFoundError') {
        errorMessage += 'No camera found. Please connect a camera and try again.';
      } else if (err.name === 'NotSupportedError') {
        errorMessage += 'Camera not supported. Please use HTTPS or a different browser.';
      } else {
        errorMessage += `Error: ${err.message}`;
      }
      
      setError(errorMessage);
      setIsCapturing(false);
    } finally {
      setIsLoading(false);
    }
  };

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current);
      captureIntervalRef.current = null;
    }
    setIsCapturing(false);
  };

  const captureImage = () => {
    if (!videoRef.current || !canvasRef.current || !selectedUserId) return;

    const video = videoRef.current;
    const canvas = canvasRef.current;
    const context = canvas.getContext('2d');

    // Set canvas size to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Draw current video frame to canvas
    context.drawImage(video, 0, 0);

    // Convert canvas to blob
    canvas.toBlob(async (blob) => {
      if (!blob) return;
      await testFaceRecognition(blob);
    }, 'image/jpeg', 0.8);
  };

  const startAutoCapture = () => {
    // Capture every 3 seconds
    captureIntervalRef.current = setInterval(captureImage, 3000);
    
    // Initial capture after 1 second
    setTimeout(captureImage, 1000);
  };

  const testFaceRecognition = async (imageBlob) => {
    if (!selectedUserId) {
      setError('Please select a user ID first');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('image', imageBlob, 'capture.jpg');
      formData.append('id_no', selectedUserId);

      const response = await fetch('http://localhost:8000/verify', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();
      setTestResult(result);
      
      // Refresh stats if test was successful
      if (result.status === 'SUCCESS') {
        fetchCurrentStats();
      }
      
      // Clear test result after 5 seconds
      setTimeout(() => {
        setTestResult(null);
      }, 5000);
    } catch (err) {
      setError('Error testing face recognition');
      console.error('Recognition error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const formatTestResultForRecognitionResult = () => {
    if (!testResult) return null;

    switch (testResult.status) {
      case 'SUCCESS':
        return {
          full_name: testResult.user.full_name,
          id_no: testResult.user.id_no,
          department: testResult.user.department,
          image_path: testResult.user.image_path,
          status: testResult.attendance.action,
          log_time: testResult.attendance.time
        };
      case 'MISMATCH':
        return {
          full_name: 'XXXXXXXXXX',
          id_no: 'XXXXXXXXXX',
          department: 'FACE MISMATCH',
          image_path: '/static/images/placeholder.jpg',
          status: 'FAILED',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_NO_FACE':
        return {
          full_name: 'XXXXXXXXXX',
          id_no: 'XXXXXXXXXX',
          department: 'NO FACE DETECTED',
          image_path: '/static/images/placeholder.jpg',
          status: 'FAILED',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_ID_NOT_FOUND':
        return {
          full_name: 'XXXXXXXXXX',
          id_no: 'XXXXXXXXXX',
          department: 'ID NOT FOUND',
          image_path: '/static/images/placeholder.jpg',
          status: 'FAILED',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      default:
        return {
          full_name: 'Unknown',
          id_no: 'Unknown',
          department: 'Unknown Status',
          image_path: '/static/images/placeholder.jpg',
          status: testResult.status,
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
    }
  };

  const onExport = async () => {
    console.log("Export button clicked!");
    try {
      const response = await fetch('http://localhost:8000/export/csv');
      if (!response.ok) throw new Error(`Server responded with status: ${response.status}`);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      const filename = `attendance_log_${new Date().toISOString().slice(0, 10)}.csv`;
      a.setAttribute('download', filename);
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error("Failed to download the file:", error);
      alert("Error: Could not download the audit log.");
    }
  };

  return (
    <div className="main-content">
       <div className="analytics-header">
        <div className="analytics-header-top">
          <h1>ANALYTICS</h1>
          <div className="actions">
            <button 
              className="icon-btn" 
              onClick={() => setShowTestSection(!showTestSection)}
              title="Toggle Face Recognition Test"
            >
              <i className="fas fa-user-check"></i>
            </button>
            <button className="icon-btn" onClick={onExport} title="Export Audit Log">
              <i className="fas fa-file-export"></i>
            </button>
          </div>
        </div>
        <div className="timestamp-wrapper">
          <i className="fas fa-calendar-alt"></i>
          <span>{dateTime}</span>
        </div>
      </div>

      {/* Face Recognition Test Section */}
      {showTestSection && (
        <div className="face-test-section">
          <div className="test-header">
            <h2>🎯 Manual Face Recognition Test</h2>
            <p>Test face recognition with manual ID selection</p>
          </div>

          <div className="test-controls">
            <div className="id-selection">
              <label htmlFor="userSelect">Select User ID:</label>
              <select 
                id="userSelect"
                value={selectedUserId} 
                onChange={(e) => setSelectedUserId(e.target.value)}
                className="user-dropdown"
              >
                <option value="">-- Select a User --</option>
                {users.map(user => (
                  <option key={user.id_no} value={user.id_no}>
                    {user.full_name} (ID: {user.id_no}) - {user.role}
                  </option>
                ))}
              </select>
            </div>

            <div className="camera-controls">
              {!isCapturing ? (
                <button 
                  className="btn btn-primary"
                  onClick={startCamera}
                  disabled={!selectedUserId || isLoading}
                >
                  {isLoading ? '🔄 Starting...' : '🎥 Start Camera Test'}
                </button>
              ) : (
                <button className="btn btn-danger" onClick={stopCamera}>
                  🛑 Stop Camera
                </button>
              )}
            </div>

            {!selectedUserId && (
              <p className="warning-text">⚠️ Please select a user ID first</p>
            )}
          </div>

          {/* Camera Feed */}
          {isCapturing && (
            <div className="camera-feed">
              <div className="video-container">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="camera-video"
                />
                <canvas ref={canvasRef} style={{ display: 'none' }} />
                {isLoading && (
                  <div className="loading-overlay">
                    <div className="loading-spinner">🔄</div>
                    <p>Testing recognition...</p>
                  </div>
                )}
              </div>
              <p className="capture-info">
                🔄 Auto-capturing every 3 seconds for face recognition
              </p>
            </div>
          )}

          {/* Error Display */}
          {error && (
            <div className="error-message">
              <p>❌ {error}</p>
            </div>
          )}
        </div>
      )}

      <div className="stat-cards">
        <StatCard icon="fa-clipboard-list" title="TOTAL ENTRIES" value={localStats.total_entries ?? 0} type="total" />

        {/* CORRECTED: Now uses localStats.students_entered */}
        <StatCard icon="fa-user-graduate" title="TOTAL STUDENTS ENTERED" value={localStats.students_entered ?? 0} type="students" />

        {/* CORRECTED: Now uses localStats.staff_entered */}
        <StatCard icon="fa-users" title="TOTAL STAFFS ENTERED" value={localStats.staff_entered ?? 0} type="staff" />

        <StatCard icon="fa-times-circle" title="FAILED SCANS" value={localStats.failed_scans ?? 0} type="failed" />
      </div>

      <div className="result-section">
        <div className="result-area">
          {testResult ? (
            <RecognitionResult recognition={formatTestResultForRecognitionResult()} />
          ) : recognition ? (
            <RecognitionResult recognition={recognition} />
          ) : (
            <div className="waiting-for-scan">
              <p>Waiting for the next scan...</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default AnalyticsDashboard;