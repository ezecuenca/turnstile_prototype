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
  const [localStats, setLocalStats] = useState(stats);
  const [isRefreshing, setIsRefreshing] = useState(false);
  
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const captureIntervalRef = useRef(null);
  const cameraWindowRef = useRef(null);

  // Fetch available users from the database
  useEffect(() => {
    fetchUsers();
    fetchCurrentStats();
    
    // Set up periodic stats refresh every 30 seconds
    const statsInterval = setInterval(fetchCurrentStats, 30000);
    
    return () => {
      clearInterval(statsInterval);
    };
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
    setIsRefreshing(true);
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
    } finally {
      setIsRefreshing(false);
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
      
      console.log('Camera access granted, opening separate window...');
      
      // Open camera in separate window
      const cameraWindow = window.open('', 'cameraWindow', 'width=500,height=450,resizable=yes,scrollbars=no');
      
      if (!cameraWindow) {
        throw new Error('Popup blocked. Please allow popups for this site.');
      }

      // Store window reference
      cameraWindowRef.current = cameraWindow;

      // Set capturing state
      setIsCapturing(true);
      streamRef.current = stream;
      
      // Create HTML for the camera window
      cameraWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
          <title>Live Camera - Face Recognition</title>
          <style>
            body { 
              margin: 0; 
              padding: 20px; 
              font-family: Arial, sans-serif; 
              background: #f0f0f0;
              display: flex;
              flex-direction: column;
              align-items: center;
            }
            .camera-container {
              background: white;
              padding: 20px;
              border-radius: 10px;
              box-shadow: 0 2px 10px rgba(0,0,0,0.1);
              text-align: center;
            }
            video { 
              width: 400px; 
              height: 300px; 
              border-radius: 8px;
              border: 2px solid #ddd;
            }
            .controls {
              margin-top: 15px;
              display: flex;
              gap: 10px;
              justify-content: center;
            }
            button {
              padding: 10px 20px;
              border: none;
              border-radius: 5px;
              cursor: pointer;
              font-size: 14px;
            }
            .btn-primary { background: #3b82f6; color: white; }
            .btn-danger { background: #ef4444; color: white; }
            .btn-primary:hover { background: #2563eb; }
            .btn-danger:hover { background: #dc2626; }
            .status {
              margin-top: 10px;
              padding: 10px;
              background: #f8fafc;
              border-radius: 5px;
              border: 1px solid #e2e8f0;
            }
          </style>
        </head>
        <body>
          <div class="camera-container">
            <h2>🎥 Live Camera Feed</h2>
            <video id="cameraVideo" autoplay playsInline muted></video>
            <div class="controls">
              <button id="closeBtn" class="btn-danger">❌ Close</button>
            </div>
            <div class="status">
              <p>✅ Camera is active - Auto-capturing every 3 seconds</p>
            </div>
          </div>
        </body>
        </html>
      `);
      
      cameraWindow.document.close();
      
      // Wait for the window to load
      cameraWindow.onload = () => {
        const video = cameraWindow.document.getElementById('cameraVideo');
        const closeBtn = cameraWindow.document.getElementById('closeBtn');
        
        video.srcObject = stream;
        
        // Handle window close
        closeBtn.onclick = () => {
          stopCamera();
          cameraWindow.close();
        };
        
        // Handle window close event
        cameraWindow.onbeforeunload = () => {
          stopCamera();
        };
        
        // Start auto-capture
        startAutoCapture();
      };
      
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
    if (cameraWindowRef.current) {
      cameraWindowRef.current = null;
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

  const captureImageFromVideo = (videoElement) => {
    if (!videoElement || !selectedUserId) return;

    // Create a temporary canvas
    const canvas = document.createElement('canvas');
    const context = canvas.getContext('2d');

    // Set canvas size to match video
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;

    // Draw current video frame to canvas
    context.drawImage(videoElement, 0, 0);

    // Convert canvas to blob
    canvas.toBlob(async (blob) => {
      if (!blob) return;
      await testFaceRecognition(blob);
    }, 'image/jpeg', 0.8);
  };

  const startAutoCapture = () => {
    // Capture every 3 seconds using the separate window video
    captureIntervalRef.current = setInterval(() => {
      // Use the stored window reference
      if (cameraWindowRef.current && cameraWindowRef.current.document) {
        const video = cameraWindowRef.current.document.getElementById('cameraVideo');
        if (video && video.readyState >= 2) { // Video has enough data
          console.log('Auto-capturing from separate window...');
          captureImageFromVideo(video);
        }
      }
    }, 3000);
    
    // Initial capture after 2 seconds to allow video to load
    setTimeout(() => {
      if (cameraWindowRef.current && cameraWindowRef.current.document) {
        const video = cameraWindowRef.current.document.getElementById('cameraVideo');
        if (video && video.readyState >= 2) {
          console.log('Initial capture from separate window...');
          captureImageFromVideo(video);
        }
      }
    }, 2000);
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
      
      // Refresh stats for both successful and failed tests
      if (result.status === 'SUCCESS' || result.status === 'MISMATCH' || result.status === 'FAIL_NO_FACE' || result.status === 'FAIL_ID_NOT_FOUND') {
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
          full_name: testResult.scanned_user ? testResult.scanned_user.full_name : 'XXXXXXXXXX',
          id_no: testResult.scanned_user ? testResult.scanned_user.id_no : 'XXXXXXXXXX',
          department: testResult.scanned_user ? testResult.scanned_user.department : 'FACE MISMATCH',
          image_path: testResult.scanned_user ? testResult.scanned_user.image_path : '/static/images/placeholder.jpg',
          status: 'FAILED',
          failure_reason: 'FACE MISMATCH',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_NO_FACE':
        return {
          full_name: 'XXXXXXXXXX',
          id_no: 'XXXXXXXXXX',
          department: 'NO FACE DETECTED',
          image_path: '/static/images/placeholder.jpg',
          status: 'FAILED',
          failure_reason: 'NO FACE DETECTED',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_ID_NOT_FOUND':
        return {
          full_name: 'XXXXXXXXXX',
          id_no: 'XXXXXXXXXX',
          department: 'ID NOT FOUND',
          image_path: '/static/images/placeholder.jpg',
          status: 'FAILED',
          failure_reason: 'ID NOT FOUND',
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
            {/* Face Recognition Controls */}
            <div className="face-recognition-controls-inline">
              <div className="id-selection">
                <select 
                  id="userSelect"
                  value={selectedUserId} 
                  onChange={(e) => setSelectedUserId(e.target.value)}
                  className="user-dropdown"
                >
                  <option value="">-- Select User --</option>
                  {users.map(user => (
                    <option key={user.id_no} value={user.id_no}>
                      {user.full_name} ({user.id_no})
                    </option>
                  ))}
                </select>
              </div>

              <div className="camera-controls">
                {!isCapturing ? (
                  <button 
                    className="btn btn-primary btn-small"
                    onClick={startCamera}
                    disabled={!selectedUserId || isLoading}
                  >
                    {isLoading ? '🔄' : '🎥'}
                  </button>
                ) : (
                  <button className="btn btn-danger btn-small" onClick={stopCamera}>
                    🛑
                  </button>
                )}
              </div>
            </div>
            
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


      {/* Error Display */}
      {error && (
        <div className="error-message">
          <p>❌ {error}</p>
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