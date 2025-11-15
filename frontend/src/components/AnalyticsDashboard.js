// AnalyticsDashboard.js

import React, { useState, useEffect, useRef } from 'react';
import StatCard from './StatCard';
import RecognitionResult from './RecognitionResult';
import RFIDScanner from './RFIDScanner';
import AuditRetentionModal from './AuditRetentionModal';
import ExportModal from './ExportModal';
import PDFPreviewModal from './PDFPreviewModal';
import './AnalyticsDashboard.css';

function AnalyticsDashboard({ stats, recognition, dateTime, onStatsUpdate }) {
  const [users, setUsers] = useState([]);
  const [selectedUserId, setSelectedUserId] = useState('');
  const [isCapturing, setIsCapturing] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [localStats, setLocalStats] = useState(stats || {
    total_entries: 0,
    students_entered: 0,
    staff_entered: 0,
    failed_scans: 0
  });
  const [isRefreshing, setIsRefreshing] = useState(false);
  
  const [rfidDetected, setRfidDetected] = useState(null);
  const [rfidUser, setRfidUser] = useState(null);
  const [isRFIDMode, setIsRFIDMode] = useState(false);
  
  const [faceScanned, setFaceScanned] = useState(false);
  const [scannedUserName, setScannedUserName] = useState('');
  
  const [showAuditRetentionModal, setShowAuditRetentionModal] = useState(false);
  
  const [showExportModal, setShowExportModal] = useState(false);
  
  const [showPDFPreview, setShowPDFPreview] = useState(false);
  const [pdfBlob, setPdfBlob] = useState(null);
  const [pdfFilename, setPdfFilename] = useState('');
  
  const [showRegistrationSuccess, setShowRegistrationSuccess] = useState(false);
  
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const captureIntervalRef = useRef(null);
  const cameraWindowRef = useRef(null);
  const faceTimeoutRef = useRef(null);
  const lastFaceTimeRef = useRef(Date.now());
  const lastCheckedDateRef = useRef(new Date().toDateString());

  const [registerModalOpen, setRegisterModalOpen] = useState(false);
  const [registerForm, setRegisterForm] = useState({
    full_name: '',
    id_no: '',
    department: '',
    role: 'student',
    rfid_uid: '',
    image: null,
  });
  const [imagePreview, setImagePreview] = useState(null);
  const [imageFile, setImageFile] = useState(null);
  const [rfidRegisterListening, setRfidRegisterListening] = useState(false);
  const [registerError, setRegisterError] = useState('');
  const [departments, setDepartments] = useState([]);
  const registerRfidWsRef = useRef(null);


  const openRegisterModal = async () => {
    const generatedId = Math.floor(10000000000 + Math.random() * 90000000000).toString();
    setRegisterForm(prev => ({ ...prev, id_no: generatedId }));
    
    try {
      const response = await fetch('http://localhost:8000/get_departments');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.success && data.departments) {
        setDepartments(data.departments);
      } else {
        // Fallback: set some default departments
        setDepartments([
          {id: 1, name: 'Computer Science Program'},
          {id: 2, name: 'Accountancy Program'},
          {id: 3, name: 'Information Technology'}
        ]);
      }
    } catch (error) {
      // Fallback: set some default departments
      setDepartments([
        {id: 1, name: 'Computer Science Program'},
        {id: 2, name: 'Accountancy Program'},
        {id: 3, name: 'Information Technology'}
      ]);
    }
    
    setRegisterModalOpen(true);
  };
  const closeRegisterModal = () => {
    setRegisterModalOpen(false);
    setRegisterForm({ full_name: '', id_no: '', department: '', role: 'student', rfid_uid: '', image: null });
    setImagePreview(null);
    setImageFile(null);
    setRegisterError('');
    setRfidRegisterListening(false);
    if (registerRfidWsRef.current) {
      registerRfidWsRef.current.close();
      registerRfidWsRef.current = null;
    }
  };

  const handleStartRFIDRegistration = async () => {
    setRegisterError('');
    setRfidRegisterListening(true);
    
    try {
      const response = await fetch('http://localhost:8000/rfid/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
    } catch (err) {
      // RFID scanner might already be running
    }
    
    if (registerRfidWsRef.current) registerRfidWsRef.current.close();
    const ws = new window.WebSocket('ws://localhost:8000/ws');
    registerRfidWsRef.current = ws;
    
    ws.onopen = () => {
      setRegisterError('✅ Ready to scan - Please tap your RFID card now...');
    };
    
    ws.onmessage = async (event) => {
      const message = event.data;
      
      if (message === 'ping' || message === 'pong' || !message.startsWith('RFID_DETECTED:')) {
        return;
      }
      
      if (message.startsWith('RFID_DETECTED:')) {
        const uid = message.split(':')[1];
        
        try {
          const response = await fetch(`http://localhost:8000/users/by-rfid/${uid}`);
          const data = await response.json();
          
          if (data.success && data.user) {
            setRegisterError('This RFID card is already assigned. Please use a different card.');
            setRfidRegisterListening(false);
            ws.close();
            registerRfidWsRef.current = null;
            return;
          }
        } catch (err) {
          // Error checking RFID
        }
        
        setRegisterForm((f) => ({ ...f, rfid_uid: uid }));
        setRfidRegisterListening(false);
        setRegisterError('');
        ws.close();
        registerRfidWsRef.current = null;
      }
    };
    
    ws.onerror = (err) => {
      setRegisterError('Cannot connect to backend for RFID. Please ensure the backend is running.');
      setRfidRegisterListening(false);
      ws.close();
      registerRfidWsRef.current = null;
    };
    
    ws.onclose = () => {
      if (rfidRegisterListening) {
        setRfidRegisterListening(false);
      }
    };
  };

  const handleRegisterInput = (e) => {
    const { name, value } = e.target;
    setRegisterForm(form => ({ ...form, [name]: value }));
  };

  const handleImageUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImageFile(file);
      setRegisterForm(form => ({ ...form, image: file }));
      const reader = new FileReader();
      reader.onload = (e) => setImagePreview(e.target.result);
      reader.readAsDataURL(file);
    }
  };

  const removeImage = () => {
    setImageFile(null);
    setImagePreview(null);
    setRegisterForm(form => ({ ...form, image: null }));
  };

  const submitRegisterForm = async (e) => {
    e.preventDefault();
    setRegisterError('');
    // Simple validation
    if (!registerForm.full_name || !registerForm.id_no || !registerForm.department || !registerForm.role || !registerForm.rfid_uid) {
      setRegisterError('All fields and RFID must be entered.');
      return;
    }
    if (!registerForm.image) {
      setRegisterError('Please upload a photo of the user.');
      return;
    }
    try {
      const formData = new FormData();
      formData.append('full_name', registerForm.full_name);
      formData.append('id_no', registerForm.id_no);
      formData.append('department', registerForm.department);
      formData.append('role', registerForm.role);
      formData.append('rfid_uid', registerForm.rfid_uid);
      formData.append('image', registerForm.image);

      const res = await fetch('http://localhost:8000/register_user', {
        method: 'POST',
        body: formData,
      });
      const responseData = await res.json();
      
      if (!res.ok || !responseData.success) {
        // Show specific error message from backend
        const errorMsg = responseData.error || 'Registration failed.';
        if (errorMsg.includes('User with this name is already registered')) {
          setRegisterError('This user is already registered in the system. Please use a different name or delete the existing user first.');
        } else if (errorMsg.includes('RFID UID already assigned')) {
          setRegisterError('This RFID card is already assigned. Please use a different card.');
        } else if (errorMsg.includes('Duplicate ID number')) {
          setRegisterError('This ID number is already registered in the system.');
        } else {
          setRegisterError(errorMsg);
        }
        return;
      }
      
      // Success!
      setShowRegistrationSuccess(true);
      closeRegisterModal();
      fetchUsers();
      fetchCurrentStats(); // Ensure the new user counts show up
      
      // Auto-hide notification after 2 seconds
      setTimeout(() => {
        setShowRegistrationSuccess(false);
      }, 2000);
    } catch (e) {
      setRegisterError('Error: ' + e.message);
    }
  };

  // Fetch available users from the database
  useEffect(() => {
    fetchUsers();
    fetchCurrentStats();
    
    // Set up periodic stats refresh every 30 seconds
    const statsInterval = setInterval(fetchCurrentStats, 30000);
    
    // Check for day change and refresh stats at midnight
    const checkDayChange = () => {
      const now = new Date();
      const currentDate = now.toDateString();
      
      // Refresh stats when date changes (new day)
      if (currentDate !== lastCheckedDateRef.current) {
        console.log('📅 Day changed - refreshing stats to show today\'s data only');
        fetchCurrentStats();
        lastCheckedDateRef.current = currentDate;
      }
    };
    
    // Check every minute for day change
    const dayChangeInterval = setInterval(checkDayChange, 60000); // Check every minute
    
    return () => {
      clearInterval(statsInterval);
      clearInterval(dayChangeInterval);
    };
  }, []);

  // Update local stats when props change
  useEffect(() => {
    if (stats) {
      setLocalStats(stats);
    }
  }, [stats]);

  const fetchUsers = async () => {
    try {
      // Add timeout to prevent hanging
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000); // 5 second timeout
      
      const response = await fetch('http://localhost:8000/get_users', {
        signal: controller.signal
      });
      clearTimeout(timeoutId);
      
      if (response.ok) {
        const userData = await response.json();
        setUsers(userData);
        // Clear any previous errors
        if (error && error.includes('fetch users')) {
          setError(null);
        }
      } else {
        console.error('Failed to fetch users:', response.status);
        setError(`Failed to fetch users from database (HTTP ${response.status})`);
        setTimeout(() => setError(null), 5000);
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        console.error('User fetch timed out');
        setError('Connection timeout - Cannot reach server');
      } else {
        console.error('Error fetching users:', err);
        setError('Error connecting to server - Please ensure backend is running');
      }
      setTimeout(() => setError(null), 5000); // Clear error after 5 seconds
    }
  };

  const fetchCurrentStats = async () => {
    setIsRefreshing(true);
    try {
      // Get today's date in LOCAL timezone (not UTC)
      const now = new Date();
      const year = now.getFullYear();
      const month = String(now.getMonth() + 1).padStart(2, '0');
      const day = String(now.getDate()).padStart(2, '0');
      const today = `${year}-${month}-${day}`;
      
      
      // Add timeout to prevent hanging requests
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
      
      try {
        let response = await fetch(`http://localhost:8000/get_attendance_stats?date=${today}`, {
          signal: controller.signal
        });
        clearTimeout(timeoutId);
        
        if (response.ok) {
          const todayStats = await response.json();
          
          // Always use today's stats (even if zero) - analytics reset daily
          setLocalStats(todayStats);
          if (onStatsUpdate) {
            onStatsUpdate(todayStats);
          }
        } else {
          // Don't show error to user if we have cached stats
          if (!localStats || localStats.total_entries === undefined) {
            setError(`Server error: Unable to fetch stats (HTTP ${response.status})`);
            setTimeout(() => setError(null), 5000); // Clear error after 5 seconds
          }
        }
      } catch (fetchError) {
        clearTimeout(timeoutId);
        if (fetchError.name === 'AbortError') {
          setError('Connection timeout - Please check if backend server is running');
          setTimeout(() => setError(null), 5000);
        } else {
          throw fetchError; // Re-throw to outer catch
        }
      }
    } catch (err) {
      // Only show error if we don't have any stats yet
      if (!localStats || localStats.total_entries === undefined) {
        if (err.message.includes('fetch')) {
          setError('Cannot connect to server - Please ensure backend is running on http://localhost:8000');
        } else {
          setError('Error loading statistics - Will retry automatically');
        }
        setTimeout(() => setError(null), 5000); // Clear error after 5 seconds
      }
    } finally {
      setIsRefreshing(false);
    }
  };

  // RFID Integration Functions
  const handleRFIDDetected = async (rfidData) => {
    setRfidDetected(rfidData.rfid_uid);
    setRfidUser(rfidData.user);
    
    // Get the stored face recognition result
    const faceResult = window.faceRecognitionResult;
    
    if (!faceResult) {
      updateCameraStatus('⚠️ Please show your face first, then scan ID', false);
      return;
    }
    
    if (rfidData.user && faceResult && faceResult.user) {
      if (faceResult.user.id_no === rfidData.user.id_no) {
        
        if (faceTimeoutRef.current) {
          clearTimeout(faceTimeoutRef.current);
          faceTimeoutRef.current = null;
        }
        
        try {
          updateCameraStatus('⏳ Logging attendance...');
          
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              const canvas = document.createElement('canvas');
              canvas.width = video.videoWidth;
              canvas.height = video.videoHeight;
              const ctx = canvas.getContext('2d');
              ctx.drawImage(video, 0, 0);
              
              canvas.toBlob(async (blob) => {
                const formData = new FormData();
                formData.append('image', blob, 'id_verification.jpg');
                formData.append('id_no', rfidData.user.id_no);
                
                const response = await fetch('http://localhost:8000/verify_face_first', {
                  method: 'POST',
                  body: formData,
                });
                
                const verificationResult = await response.json();
                
                // CRITICAL FIX: Use RFID user data if verification result doesn't include it
                const userData = verificationResult.user || rfidData.user || faceResult.user;
                const attendanceData = verificationResult.attendance || {};
                
                setTestResult({
                  status: 'SUCCESS',
                  user: userData,
                  attendance: attendanceData,
                  id_verified: true,
                  rfid_confirmed: true,
                  isRFIDMode: true
                });
                
                updateCameraStatus('✅ SUCCESS - Match confirmed!');
                
                setTimeout(() => {
                  fetchCurrentStats();
                }, 100);
                
                setTimeout(() => {
                  setTestResult(null);
                  setRfidDetected(null);
                  setRfidUser(null);
                  setFaceScanned(false);
                  setScannedUserName('');
                  window.faceRecognitionResult = null;
                  updateCameraStatus('📸 Ready for next person - Show your face to the camera');
                }, 1000);
              }, 'image/jpeg');
            }
          }
        } catch (error) {
          updateCameraStatus('❌ Error logging attendance', false);
        }
        
        setTimeout(() => {
          setTestResult(null);
          setRfidDetected(null);
          setRfidUser(null);
          window.faceRecognitionResult = null;
          setFaceScanned(false);
          setScannedUserName('');
          
          updateCameraStatus('📸 Ready for next person - Show your face to the camera');
          
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              startContinuousFaceRecognition(video);
            }
          }
        }, 1500);
      } else {
        
        if (faceTimeoutRef.current) {
          clearTimeout(faceTimeoutRef.current);
          faceTimeoutRef.current = null;
        }
        
        try {
          await fetch('http://localhost:8000/log_failed_scan', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              scanned_id: rfidData.user.id_no,
              failure_type: 'Face Mismatch',
              failure_reason: `Face Mismatch - ID Used: ${rfidData.user.id_no}`
            })
          });
        } catch (error) {
        }
        
        setTestResult({
          status: 'MISMATCH_WARNING',
          user: rfidData.user, // Show ID card user info
          recognized_user: faceResult.user, // Store face for error message
          scanned_user: rfidData.user,
          isRFIDMode: true
        });
        
        updateCameraStatus('❌ MISMATCH - Face and ID do not match!');
        
        setTimeout(() => {
          fetchCurrentStats();
        }, 100);
        
        setTimeout(() => {
          setTestResult(null);
          setRfidDetected(null);
          setRfidUser(null);
          window.faceRecognitionResult = null;
          setFaceScanned(false);
          setScannedUserName('');
          
          updateCameraStatus('📸 Ready for next person - Show your face to the camera');
          
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              startContinuousFaceRecognition(video);
            }
          }
        }, 1500);
      }
    } else {
      updateCameraStatus('⚠️ Error - Please try again', false);
    }
  };

  const handleRFIDError = (error) => {
    setError(`RFID Scanner Error: ${error}`);
  };

  const handleStopRFIDScanning = () => {
    
    if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
      cameraWindowRef.current.close();
      cameraWindowRef.current = null;
    }
    
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    
    if (faceTimeoutRef.current) {
      clearTimeout(faceTimeoutRef.current);
      faceTimeoutRef.current = null;
    }
    
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current);
      captureIntervalRef.current = null;
    }
    
    setIsCapturing(false);
    setTestResult(null);
    setRfidDetected(null);
    setRfidUser(null);
    setFaceScanned(false);
    setScannedUserName('');
    setError(null);
    
    // Clear stored face recognition result
    window.faceRecognitionResult = null;
    
    console.log('✅ Camera closed and system reset - Ready to start again');
  };

  const handleStartRFIDScanning = async () => {
    console.log('🎥 Opening camera for FACE-FIRST recognition...');
    console.log('📋 Flow: 1. Face Recognition → 2. RFID Confirmation');
    try {
      // CRITICAL FIX: Clear ALL previous states before starting
      setError(null);
      setTestResult(null);
      setRfidDetected(null);
      setRfidUser(null);
      setSelectedUserId('');
      setFaceScanned(false);
      setScannedUserName('');
      setIsLoading(true);
      
      // Get available devices first
      const devices = await navigator.mediaDevices.enumerateDevices();
      const videoDevices = devices.filter(device => device.kind === 'videoinput');
      
      console.log('Available cameras:', videoDevices.map(d => ({ label: d.label, deviceId: d.deviceId })));
      
      // Use the external camera (first device) for frontend
      let stream;
      if (videoDevices.length > 0) {
        console.log('Using external camera (first device) for frontend');
        try {
          stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
              width: 640, 
              height: 480,
              deviceId: { exact: videoDevices[0].deviceId } // Force use of first camera (external)
            } 
          });
        } catch (error) {
          console.log('Failed to use first camera, falling back to default:', error);
          stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
              width: 640, 
              height: 480
            } 
          });
        }
      } else {
        console.log('No cameras available');
        throw new Error('No cameras found');
      }
      
      console.log('Camera access granted for RFID preview');
      
      // Open camera in separate window (preview mode)
      const cameraWindow = window.open('', 'cameraWindow', 'width=500,height=450,resizable=yes,scrollbars=no');
      
      if (!cameraWindow) {
        throw new Error('Popup blocked. Please allow popups for this site.');
      }

      // Store window reference
      cameraWindowRef.current = cameraWindow;
      setIsCapturing(true);
      streamRef.current = stream;
      
      // Create camera window content (preview mode)
      cameraWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
          <title>RFID Scanner - Camera Preview</title>
          <style>
            body { 
              font-family: Arial, sans-serif; 
              margin: 0; 
              padding: 20px; 
              background: #f5f5f5;
              text-align: center;
            }
            .container {
              background: white;
              border-radius: 10px;
              padding: 20px;
              box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            video {
              width: 100%;
              max-width: 400px;
              height: auto;
              border-radius: 8px;
              margin: 10px 0;
            }
            .btn-danger {
              background: #dc3545;
              color: white;
              border: none;
              padding: 10px 20px;
              border-radius: 5px;
              cursor: pointer;
              font-size: 14px;
            }
            .btn-danger:hover {
              background: #c82333;
            }
            .status {
              margin: 10px 0;
              padding: 10px;
              border-radius: 5px;
              background: #e3f2fd;
              color: #1976d2;
            }
            .waiting {
              background: #fff3cd;
              color: #856404;
            }
          </style>
        </head>
        <body>
          <div class="container">
            <h3>🎥 RFID Scanner - Camera Preview</h3>
            <video id="cameraVideo" autoplay playsInline muted></video>
            <div class="controls">
              <button id="closeBtn" class="btn-danger">❌ Close</button>
            </div>
            <div class="status">
              <p>📸 Recognizing face... Show your face to the camera</p>
            </div>
          </div>
        </body>
        </html>
      `);
      
      cameraWindow.document.close();
      
      cameraWindow.onload = () => {
        const video = cameraWindow.document.getElementById('cameraVideo');
        const closeBtn = cameraWindow.document.getElementById('closeBtn');
        
        video.srcObject = stream;
        
        closeBtn.onclick = () => {
          stopCamera();
          cameraWindow.close();
        };
        
        cameraWindow.onbeforeunload = () => {
          stopCamera();
        };
        
        // FACE-FIRST: Start continuous face recognition immediately
        console.log('🚀 Starting continuous face recognition...');
        startContinuousFaceRecognition(video);
      };
      
      setIsLoading(false);
      
    } catch (error) {
      console.error('Camera preview error:', error);
      setIsLoading(false);
      
      if (error.name === 'NotAllowedError') {
        setError('Camera permission denied. Please allow camera access and try again.');
      } else if (error.name === 'NotFoundError') {
        setError('No camera found. Please connect a camera and try again.');
      } else if (error.name === 'NotSupportedError') {
        setError('Camera not supported in this browser. Please try a different browser.');
      } else {
        setError(`Camera error: ${error.message}`);
      }
    }
  };

  const startCameraForRFIDUser = async (user) => {
    try {
      setError(null);
      setIsLoading(true);
      
      // Clear any existing test result
      setTestResult(null);

      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: 640, 
          height: 480,
          facingMode: 'user'
        } 
      });
      
      console.log('Camera access granted for RFID user:', user.full_name);
      
      // Open camera in separate window
      const cameraWindow = window.open('', 'cameraWindow', 'width=500,height=450,resizable=yes,scrollbars=no');
      
      if (!cameraWindow) {
        throw new Error('Popup blocked. Please allow popups for this site.');
      }

      // Store window reference
      cameraWindowRef.current = cameraWindow;
      setIsCapturing(true);
      streamRef.current = stream;
      
      // Create camera window content
      cameraWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
          <title>RFID + Face Recognition - ${user.full_name}</title>
          <style>
            body { 
              font-family: Arial, sans-serif; 
              margin: 0; 
              padding: 20px; 
              background: #f5f5f5;
              text-align: center;
            }
            .camera-container {
              background: white;
              border-radius: 10px;
              padding: 20px;
              box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h2 { color: #0A2647; margin-bottom: 15px; }
            video { 
              width: 400px; 
              height: 300px; 
              border-radius: 8px; 
              border: 2px solid #ddd; 
            }
            .controls { margin-top: 15px; }
            .btn-danger { 
              background: #dc3545; 
              color: white; 
              border: none; 
              padding: 10px 20px; 
              border-radius: 5px; 
              cursor: pointer; 
              font-size: 14px;
            }
            .btn-danger:hover { background: #c82333; }
            .status { 
              margin-top: 15px; 
              padding: 10px; 
              background: #d4edda; 
              color: #155724; 
              border-radius: 5px; 
            }
            .user-info {
              background: #e3f2fd;
              padding: 10px;
              border-radius: 5px;
              margin-bottom: 15px;
              color: #0A2647;
            }
          </style>
        </head>
        <body>
          <div class="camera-container">
            <h2>🎥 RFID + Face Recognition</h2>
            <div class="user-info">
              <strong>User:</strong> ${user.full_name}<br>
              <strong>ID:</strong> ${user.id_no}<br>
              <strong>Role:</strong> ${user.role}<br>
              <strong>RFID:</strong> ${rfidDetected}
            </div>
            <video id="cameraVideo" autoplay playsInline muted></video>
            <div class="controls">
              <button id="closeBtn" class="btn-danger">❌ Close</button>
            </div>
            <div class="status">
              <p>✅ Camera is active - Single capture in 2 seconds</p>
            </div>
          </div>
        </body>
        </html>
      `);
      
      cameraWindow.document.close();
      
      cameraWindow.onload = () => {
        const video = cameraWindow.document.getElementById('cameraVideo');
        const closeBtn = cameraWindow.document.getElementById('closeBtn');
        
        video.srcObject = stream;
        
        closeBtn.onclick = () => {
          stopCamera();
          cameraWindow.close();
        };
        
        cameraWindow.onbeforeunload = () => {
          stopCamera();
        };
        
        // Start auto-capture for RFID user
        startAutoCaptureForRFID(user);
      };
      
      setIsLoading(false);
      
    } catch (error) {
      console.error('Camera error:', error);
      setIsLoading(false);
      
      if (error.name === 'NotAllowedError') {
        setError('Camera permission denied. Please allow camera access and try again.');
      } else if (error.name === 'NotFoundError') {
        setError('No camera found. Please connect a camera and try again.');
      } else if (error.name === 'NotSupportedError') {
        setError('Camera not supported in this browser. Please try a different browser.');
      } else {
        setError(`Camera error: ${error.message}`);
      }
    }
  };

  const startAutoCaptureForRFID = (user) => {
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current);
    }

    // Single capture after 2 seconds (give user time to position)
    captureIntervalRef.current = setTimeout(() => {
      const video = cameraWindowRef.current?.document.getElementById('cameraVideo');
      if (video && video.readyState === 4) {
        captureImageFromVideoRFID(video, user);
      }
    }, 2000); // Single capture after 2 seconds
  };

  const captureImageFromVideoRFID = (videoElement, user) => {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;
    
    ctx.drawImage(videoElement, 0, 0);
    
    canvas.toBlob(async (blob) => {
      if (blob) {
        const formData = new FormData();
        formData.append('image', blob, 'capture.jpg');
        formData.append('id_no', user.id_no);
        
        try {
          // UPDATED: Use new face-first verification for faster RFID scanning
          const response = await fetch('http://localhost:8000/verify_face_first', {
            method: 'POST',
            body: formData,
          });
          
          const result = await response.json();
          
          // Format result for RFID user
          const formattedResult = formatRFIDTestResult(result, user);
          setTestResult(formattedResult);
          
          // Clear RFID mode and result after successful verification
          if (result.status === 'SUCCESS') {
            // SPEED OPTIMIZATION: Auto-clear after 1 second to prepare for next user
            setTimeout(() => {
              setIsRFIDMode(false);
              setRfidDetected(null);
              setRfidUser(null);
              setSelectedUserId('');
              setTestResult(null); // Clear the recognition result after 1 second
              console.log('🔄 Cleared result - Ready for next user');
            }, 1000);
          } else {
            // For failed attempts, clear after 1 second
            setTimeout(() => {
              setTestResult(null);
              console.log('🔄 Cleared failed result - Ready for next user');
            }, 1000);
          }
          
          // Update stats
          fetchCurrentStats();
          
        } catch (error) {
          console.error('RFID verification error:', error);
          setError('Face verification failed. Please try again.');
        }
      }
    }, 'image/jpeg', 0.8);
  };

  const formatRFIDTestResult = (result, rfidUser) => {
    const currentTime = new Date().toLocaleTimeString();
    
    if (result.status === 'SUCCESS') {
      // Backend returns user data at top level (result.full_name) OR nested (result.user.full_name)
      const userData = result.user || result; // Try nested first, fallback to top level
      
      const formattedResult = {
        status: result.attendance?.action || 'TIME IN', // Use actual attendance action (TIME IN/TIME OUT)
        full_name: userData.full_name || 'Unknown',
        id_no: userData.id_no || 'Unknown',
        department: userData.department || 'Unknown',
        role: userData.role || 'Unknown',
        image_path: userData.image_path || '/static/images/placeholder.jpg',
        log_time: result.attendance?.time || currentTime,
        isRFIDMode: true,
        rfid_uid: rfidDetected,
        id_verified: result.id_verified
      };
        return formattedResult;
    } else if (result.status === 'MISMATCH_WARNING') {
      // New status from face-first verification
      return {
        status: 'FAILED',
        full_name: result.recognized_user?.full_name || rfidUser.full_name,
        id_no: result.recognized_user?.id_no || rfidUser.id_no,
        department: result.recognized_user?.department || rfidUser.department,
        role: result.recognized_user?.role || rfidUser.role,
        image_path: result.recognized_user?.image_path || rfidUser.image_path,
        log_time: currentTime,
        failure_reason: `Face Mismatch - ID Used: ${result.scanned_id || rfidUser.id_no}`,
        isRFIDMode: true,
        rfid_uid: rfidDetected
      };
    } else if (result.status === 'MISMATCH') {
      // Legacy status from old endpoint
      return {
        status: 'FAILED',
        full_name: result.scanned_user?.full_name || rfidUser.full_name,
        id_no: result.scanned_user?.id_no || rfidUser.id_no,
        department: result.scanned_user?.department || rfidUser.department,
        role: result.scanned_user?.role || rfidUser.role,
        image_path: result.scanned_user?.image_path || rfidUser.image_path,
        log_time: currentTime,
        failure_reason: `Face Mismatch - ID Used: ${result.scanned_user?.id_no || rfidUser.id_no}`,
        isRFIDMode: true,
        rfid_uid: rfidDetected
      };
    } else if (result.status === 'FAIL_FACE_NOT_RECOGNIZED') {
      // New status from face-first verification
      return {
        status: 'FAILED',
        full_name: rfidUser.full_name,
        id_no: rfidUser.id_no,
        department: rfidUser.department,
        role: rfidUser.role,
        image_path: rfidUser.image_path,
        log_time: currentTime,
        failure_reason: 'Face Not Recognized',
        isRFIDMode: true,
        rfid_uid: rfidDetected
      };
    } else if (result.status === 'FAIL_SPOOFING_DETECTED') {
      return {
        status: 'FAILED',
        full_name: rfidUser.full_name,
        id_no: rfidUser.id_no,
        department: rfidUser.department,
        role: rfidUser.role,
        image_path: rfidUser.image_path,
        log_time: currentTime,
        failure_reason: 'Spoofing Detected',
        isRFIDMode: true,
        rfid_uid: rfidDetected
      };
    } else {
      // Default failure handling
      return {
        status: 'FAILED',
        full_name: rfidUser.full_name,
        id_no: rfidUser.id_no,
        department: rfidUser.department,
        role: rfidUser.role,
        image_path: rfidUser.image_path,
        log_time: currentTime,
        failure_reason: 'Verification Failed',
        isRFIDMode: true,
        rfid_uid: rfidDetected
      };
    }
  };

  // Manual camera functions removed - only RFID-triggered camera is used now
  const startCamera = async () => {
    // This function is no longer used - camera is only triggered by RFID detection
    console.log('Manual camera start disabled - use RFID detection instead');
    return;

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

  // Manual capture functions removed - only RFID-triggered capture is used now
  const captureImage = () => {
    console.log('Manual capture disabled - use RFID detection instead');
    return;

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

  // NEW: One-time face recognition for face-first flow
  const startContinuousFaceRecognition = (videoElement) => {
    console.log('📸 Capturing face for recognition (one time)...');
    
    // OPTIMIZATION: Reduced camera stabilization from 1 second to 500ms for faster recognition
    setTimeout(() => {
      if (!cameraWindowRef.current || cameraWindowRef.current.closed) {
        console.log('Camera closed, skipping face recognition');
    return;
      }
      
      console.log('📷 Capturing frame for face recognition...');
      captureFaceForRecognition(videoElement);
    }, 500);
  };
  
  // NEW: Check continuously if face has moved away (no face for 2 seconds = auto-reset)
  // SIMPLIFIED: Just assume face is still there unless proven otherwise
  const startNoFaceDetectionCheck = () => {
    // Since we already recognized the face, we just wait for either:
    // 1. ID scan (handled by handleRFIDDetected)
    // 2. Timeout (5 seconds - handled by faceTimeoutRef)
    // 
    // The "no face for 2 seconds" check is now disabled to prevent 
    // continuous API calls that update analytics
    
    // If you want to re-enable it, you would need a simple face detection
    // API endpoint that doesn't do recognition or log anything
    console.log('Face presence monitoring: Relying on timeout mechanism');
  };
  
  const updateCameraStatus = (message, isWaiting = false) => {
    if (!cameraWindowRef.current || cameraWindowRef.current.closed) return;
    
    const statusDiv = cameraWindowRef.current.document.querySelector('.status');
    if (statusDiv) {
      statusDiv.className = isWaiting ? 'status waiting' : 'status';
      statusDiv.innerHTML = `<p>${message}</p>`;
    }
  };
  
  const captureFaceForRecognition = (videoElement) => {
    if (!videoElement) return;
    
    console.log('📸 Capturing face frame...');
    updateCameraStatus('📸 Processing face...');
    
    // Create canvas to capture frame
    const canvas = document.createElement('canvas');
    const context = canvas.getContext('2d');
    
    // OPTIMIZATION: Resize to 640x480 for faster processing
    const targetWidth = 640;
    const targetHeight = 480;
    canvas.width = targetWidth;
    canvas.height = targetHeight;
    
    // Draw video frame scaled down
    context.drawImage(videoElement, 0, 0, targetWidth, targetHeight);
    
    // Convert to blob and send for recognition
    // OPTIMIZATION: Reduced quality to 0.6 for faster upload
    canvas.toBlob(async (blob) => {
      if (blob) {
        await testFaceRecognition(blob);
      }
    }, 'image/jpeg', 0.6);
  };

  // Manual test functions removed - only RFID-triggered testing is used now
  const testFaceRecognition = async (imageBlob) => {
    setIsLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('image', imageBlob, 'capture.jpg');
      

      if (selectedUserId) {
      formData.append('id_no', selectedUserId);
      }

      const response = await fetch('http://localhost:8000/verify_face_first', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();
      
      if (result.status === 'SUCCESS' || result.user) {
        const userName = result.user ? result.user.full_name : 'User';
        updateCameraStatus(`✅ Face recognized: ${userName} - Now tap your ID card!`, true);
        
        // Update last face detection time
        lastFaceTimeRef.current = Date.now();
        
        // Store the face recognition result temporarily (not in testResult yet)
        setRfidUser(null); // Clear any old RFID data
        // We'll store this in a temp variable or state
        window.faceRecognitionResult = result; // Temporary storage
        
        // Set face scanned indicator
        setFaceScanned(true);
        setScannedUserName(userName);
        
        // FLEXIBLE MODE: Auto-reset after 5 seconds if no ID is scanned
        // This allows the next person to scan their face if current person doesn't scan ID
        if (faceTimeoutRef.current) {
          clearTimeout(faceTimeoutRef.current);
        }
        faceTimeoutRef.current = setTimeout(() => {
          console.log('⏰ Face recognition timeout (5s) - resetting for next person');
          window.faceRecognitionResult = null;
          setFaceScanned(false);
          setScannedUserName('');
          updateCameraStatus('📸 Ready for next person - Show your face to the camera');
          
          // Start face recognition again for next person
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              startContinuousFaceRecognition(video);
            }
          }
        }, 5000); // 5 seconds timeout
        
        // NEW: Start checking if face moves away (no face detected for 2 seconds)
        startNoFaceDetectionCheck();
      } else if (result.status === 'FAIL_NO_FACE') {
        // Directly go to ready status, no intermediate error message
        // Note: Not a failed scan - just no face detected (not a security issue)
        updateCameraStatus('📸 Ready for next person...');
        // Start new cycle immediately
        if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
          const video = cameraWindowRef.current.document.getElementById('cameraVideo');
          if (video) {
            startContinuousFaceRecognition(video);
          }
        }
      } else if (result.status === 'FAIL_MULTIPLE_FACES') {
        // Multiple faces detected - just show warning in camera status, no failed result card
        updateCameraStatus('⚠️ Multiple faces detected - Only one person at a time please');
        // Start new cycle after 2 seconds
        setTimeout(() => {
          updateCameraStatus('📸 Ready for next person...');
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              startContinuousFaceRecognition(video);
            }
          }
        }, 2000);
      } else if (result.status === 'FAIL_FACE_NOT_RECOGNIZED') {
        updateCameraStatus('❌ Face not recognized - Not in database', false);
        
        // Show failed result in the result area
        setTestResult({
          status: 'FAIL_FACE_NOT_RECOGNIZED',
          message: 'Face not recognized - Not registered in the database',
          isRFIDMode: false
        });
        
        // Refresh failed scans stats
        fetchCurrentStats();
        
        // SPEED OPTIMIZATION: Clear result and start new cycle after 1 second
        setTimeout(() => {
          setTestResult(null);
          updateCameraStatus('📸 Ready - Show your face to the camera');
          console.log('🔄 Cleared failed result - Ready for next scan');
          if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
            const video = cameraWindowRef.current.document.getElementById('cameraVideo');
            if (video) {
              startContinuousFaceRecognition(video);
            }
          }
        }, 1000);
      } else if (result.status === 'FAIL_SPOOFING_DETECTED') {
        // IMPORTANT: During continuous scanning, liveness failures are often false positives
        // (bad lighting, motion blur, etc.) - DON'T show error card, just silently retry
        // Only log spoofing if it's a confirmed identity attempt (with ID scan)
        updateCameraStatus('📸 Scanning... Show your face clearly');
        
        // DON'T set testResult - no error card for liveness check during scanning
        // Just continue scanning for next frame
        if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
          const video = cameraWindowRef.current.document.getElementById('cameraVideo');
          if (video) {
            startContinuousFaceRecognition(video);
          }
        }
      } else {
        // Unknown status - silently retry
        updateCameraStatus('📸 Ready - Show your face to the camera');
        if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
          const video = cameraWindowRef.current.document.getElementById('cameraVideo');
          if (video) {
            startContinuousFaceRecognition(video);
          }
        }
      }
      
      // Refresh stats only for actual failed scans (face not in database)
      // NOT for detection failures (no face, liveness, quality issues) during continuous scanning
      if (result.status === 'FAIL_FACE_NOT_RECOGNIZED') {
        fetchCurrentStats();
      }
      
      // Don't set testResult here - it will be set after ID scan confirmation
    } catch (err) {
      setError('Error testing face recognition');
      updateCameraStatus('❌ Error processing face - Please try again', false);
      console.error('Recognition error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const formatTestResultForRecognitionResult = () => {
    if (!testResult) return null;

    // Handle RFID results - format them properly
    if (testResult.isRFIDMode) {
      // Check if data is nested under 'user' property or at top level
      const userData = testResult.user || testResult;
      const attendanceData = testResult.attendance || {};
      
      return {
        full_name: userData.full_name || testResult.full_name || 'Unknown',
        id_no: userData.id_no || testResult.id_no || 'Unknown',
        department: userData.department || testResult.department || 'Unknown',
        image_path: userData.image_path || testResult.image_path || '/static/images/placeholder.jpg',
        status: attendanceData.action || testResult.status || 'TIME IN',
        log_time: attendanceData.time || testResult.log_time || new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}),
        failure_reason: testResult.failure_reason || null,
        id_verified: testResult.id_verified
      };
    }

    switch (testResult.status) {
      case 'SUCCESS':
        // Add safety check for user object
        if (!testResult.user) {
          console.error('❌ testResult.user is undefined in SUCCESS case');
          return {
            full_name: 'ERROR',
            id_no: 'UNKNOWN',
            department: 'DATA ERROR',
            image_path: '/static/images/urioslogo.jpg',
            status: 'FAILED',
            failure_reason: 'User data missing',
            log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
          };
        }
        return {
          full_name: testResult.user.full_name,
          id_no: testResult.user.id_no,
          department: testResult.user.department,
          image_path: testResult.user.image_path,
          status: testResult.attendance?.action || 'TIME IN',
          log_time: testResult.attendance?.time || new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}),
          id_verified: testResult.id_verified
        };
      case 'MISMATCH_WARNING':
        // New status from face-first verification
        return {
          full_name: testResult.recognized_user ? testResult.recognized_user.full_name : 'XXXXXXXXXX',
          id_no: testResult.recognized_user ? testResult.recognized_user.id_no : 'XXXXXXXXXX',
          department: testResult.recognized_user ? testResult.recognized_user.department : 'FACE/ID MISMATCH',
          image_path: testResult.recognized_user ? testResult.recognized_user.image_path : '/static/images/placeholder.jpg',
          status: 'FAILED',
          failure_reason: `Face Mismatch - ID Used: ${testResult.scanned_id || 'Unknown'}`,
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'MISMATCH':
        return {
          full_name: testResult.scanned_user ? testResult.scanned_user.full_name : 'XXXXXXXXXX',
          id_no: testResult.scanned_user ? testResult.scanned_user.id_no : 'XXXXXXXXXX',
          department: testResult.scanned_user ? testResult.scanned_user.department : 'FACE MISMATCH',
          image_path: testResult.scanned_user ? testResult.scanned_user.image_path : '/static/images/placeholder.jpg',
          status: 'FAILED',
          failure_reason: `Face Mismatch - ID Used: ${testResult.scanned_user ? testResult.scanned_user.id_no : 'Unknown'}`,
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_FACE_NOT_RECOGNIZED':
        // New status from face-first verification
        return {
          full_name: 'UNREGISTERED',
          id_no: 'NOT IN DATABASE',
          department: 'ACCESS DENIED',
          image_path: '/static/images/urioslogo.jpg',
          status: 'FAILED',
          failure_reason: 'Face Not Recognized',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_NO_FACE':
        return {
          full_name: 'NO FACE',
          id_no: 'NOT DETECTED',
          department: 'SHOW YOUR FACE',
          image_path: '/static/images/urioslogo.jpg',
          status: 'FAILED',
          failure_reason: 'No Face Detected',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_ID_NOT_FOUND':
        return {
          full_name: 'UNKNOWN ID',
          id_no: 'NOT REGISTERED',
          department: 'ACCESS DENIED',
          image_path: '/static/images/urioslogo.jpg',
          status: 'FAILED',
          failure_reason: 'ID Not Found',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      case 'FAIL_SPOOFING_DETECTED':
        return {
          full_name: 'SPOOFING ATTEMPT',
          id_no: 'FAKE FACE DETECTED',
          department: 'ACCESS DENIED',
          image_path: '/static/images/urioslogo.jpg',
          status: 'FAILED',
          failure_reason: 'Spoofing Detected',
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
      default:
        return {
          full_name: 'Unknown',
          id_no: 'Unknown',
          department: 'Unknown Status',
          image_path: '/static/images/urioslogo.jpg',
          status: testResult.status,
          log_time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})
        };
    }
  };

  const onExport = async (exportType = 'both') => {
    console.log(`Export button clicked! Type: ${exportType}`);
    try {
      let endpoint = 'http://localhost:8000/export/csv';
      let filename = `complete_audit_log_${new Date().toISOString().slice(0, 10)}.pdf`;
      
      if (exportType === 'attendance') {
        endpoint = 'http://localhost:8000/export/attendance';
        filename = `attendance_logs_${new Date().toISOString().slice(0, 10)}.pdf`;
      } else if (exportType === 'failed-scans') {
        endpoint = 'http://localhost:8000/export/failed-scans';
        filename = `failed_scans_${new Date().toISOString().slice(0, 10)}.pdf`;
      }
      
      const response = await fetch(endpoint);
      if (!response.ok) throw new Error(`Server responded with status: ${response.status}`);
      
      // Check if response is PDF
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/pdf')) {
        // For PDF files, show in popup modal
        const blob = await response.blob();
        setPdfBlob(blob);
        setPdfFilename(filename);
        setShowPDFPreview(true);
      } else {
        // Fallback for non-PDF files
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.setAttribute('download', filename);
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }
    } catch (error) {
      console.error("Failed to download the file:", error);
      alert("Error: Could not download the audit log.");
      throw error; // Re-throw for modal to handle
    }
  };

  const handleExportClick = () => {
    setShowExportModal(true);
  };

  const handleCloseExportModal = () => {
    setShowExportModal(false);
  };

  const handleClosePDFPreview = () => {
    setShowPDFPreview(false);
    setPdfBlob(null);
    setPdfFilename('');
  };

  const handleAuditRetention = () => {
    setShowAuditRetentionModal(true);
  };

  const handleCloseAuditRetentionModal = () => {
    setShowAuditRetentionModal(false);
  };

  return (
    <div className="main-content">
       <div className="analytics-header">
        <div className="analytics-header-top">
          <h1>ANALYTICS</h1>
          <div className="actions">
            <button className="icon-btn" onClick={openRegisterModal} title="Register New User"><i className="fas fa-user-plus"></i></button>
            <RFIDScanner 
              onRFIDDetected={handleRFIDDetected}
              onError={handleRFIDError}
              onStartScanning={handleStartRFIDScanning}
              onStopScanning={handleStopRFIDScanning}
            />
            
            <button className="icon-btn" onClick={handleAuditRetention} title="View 30-Day Audit Retention">
              <i className="fas fa-clock"></i>
            </button>
            
            <button className="icon-btn" onClick={handleExportClick} title="Export Audit Log">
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
        <StatCard 
          icon="fa-clipboard-list" 
          title="TOTAL ENTRIES" 
          value={localStats?.total_entries ?? 0} 
          type="total" 
        />

        {/* CORRECTED: Now uses localStats.students_entered */}
        <StatCard 
          icon="fa-user-graduate" 
          title="TOTAL STUDENTS ENTERED" 
          value={localStats?.students_entered ?? 0} 
          type="students" 
        />

        {/* CORRECTED: Now uses localStats.staff_entered */}
        <StatCard 
          icon="fa-users" 
          title="TOTAL STAFFS ENTERED" 
          value={localStats?.staff_entered ?? 0} 
          type="staff" 
        />

        <StatCard 
          icon="fa-times-circle" 
          title="FAILED SCANS" 
          value={localStats?.failed_scans ?? 0} 
          type="failed" 
        />
      </div>

      <div className="result-section">
        <div className="result-area">
          {faceScanned && !testResult && (
            <div className="face-scan-indicator">
              ✓ Face scanned: {scannedUserName} - Waiting for ID...
            </div>
          )}
          {testResult ? (
            <RecognitionResult recognition={formatTestResultForRecognitionResult()} />
          ) : recognition ? (
            <RecognitionResult recognition={recognition} />
          ) : (
            <div className="waiting-for-scan">
              <p>Waiting for the scan result...</p>
            </div>
          )}
        </div>
      </div>
      
      {/* Audit Retention Modal */}
      <AuditRetentionModal 
        isOpen={showAuditRetentionModal}
        onClose={handleCloseAuditRetentionModal}
      />
      
      {/* Export Modal */}
      <ExportModal 
        isOpen={showExportModal}
        onClose={handleCloseExportModal}
        onExport={onExport}
      />
      
      {/* PDF Preview Modal */}
      <PDFPreviewModal 
        isOpen={showPDFPreview}
        onClose={handleClosePDFPreview}
        pdfBlob={pdfBlob}
        filename={pdfFilename}
      />
      
      {/* Registration Success Notification */}
      {showRegistrationSuccess && (
        <div className="login-success-notification">
          <i className="fas fa-check-circle"></i>
          <span>User registered successfully!</span>
        </div>
      )}

      {registerModalOpen && (
        <div className="modal-backdrop">
          <div className="modal register-modal">
            <h2>Register New User</h2>
            <form onSubmit={submitRegisterForm}>
              <label>Name:<input name="full_name" value={registerForm.full_name} onChange={handleRegisterInput} autoFocus /></label>
              <label>ID Number:<input name="id_no" value={registerForm.id_no} readOnly style={{backgroundColor: '#f8f9fa', color: '#6c757d'}} /></label>
              <label>Department:
                <select name="department" value={registerForm.department} onChange={handleRegisterInput}>
                  <option value="">Select Department</option>
                  {departments.length > 0 ? departments.map(dept => (
                    <option key={dept.id} value={dept.name}>{dept.name}</option>
                  )) : <option disabled>Loading departments...</option>}
                </select>
              </label>
              <label>Role:<select name="role" value={registerForm.role} onChange={handleRegisterInput}>
                <option value="student">Student</option>
                <option value="staff">Staff</option>
              </select></label>
              <div className="form-full-width">
                <label>
                  Photo:
                  <input type="file" accept="image/*" onChange={handleImageUpload} style={{marginTop: '5px'}} />
                  {imagePreview && (
                    <div className="image-preview-container">
                      <img src={imagePreview} alt="Preview" />
                      <button type="button" onClick={removeImage} className="remove-image-btn">Remove</button>
                    </div>
                  )}
                </label>
              </div>
              <div className="form-full-width">
                <label>
                  RFID Card:
                  {registerForm.rfid_uid ? (
                    <span className="rfid-uid">{registerForm.rfid_uid}</span>
                  ) : (
                    <button type="button" onClick={handleStartRFIDRegistration} disabled={rfidRegisterListening}>{rfidRegisterListening ? 'Listening for card...' : 'Assign RFID Card'}</button>
                  )}
                </label>
              </div>
              
              {/* Error message with fixed height to prevent layout shift */}
              <div className="error-message" style={{visibility: registerError ? 'visible' : 'hidden'}}>
                {registerError || 'Placeholder'}
              </div>
              
              <div style={{display:'flex', gap:'10px', marginTop:8}}>
                <button type="submit" className="btn btn-primary">Register</button>
                <button type="button" className="btn btn-secondary" onClick={closeRegisterModal}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default AnalyticsDashboard;