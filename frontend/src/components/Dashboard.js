// Dashboard.js

import React, { useState, useEffect, useRef } from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import AnalyticsDashboard from './AnalyticsDashboard';

function Dashboard({ onLogout }) {
  const [stats, setStats] = useState({
    total_entries: 0,
    students_entered: 0,
    staff_entered: 0,
    failed_scans: 0,
  });

  const handleStatsUpdate = (newStats) => {
    setStats(newStats);
  };
  const [recognition, setRecognition] = useState(null);
  const [dateTime, setDateTime] = useState(new Date().toLocaleString());
  const [showSuccessNotification, setShowSuccessNotification] = useState(false);
  const ws = useRef(null);
  const recognitionTimer = useRef(null);
  const pingInterval = useRef(null);
  const reconnectTimeout = useRef(null);

  useEffect(() => {
    // Check if we should show login success notification
    const showLoginSuccess = sessionStorage.getItem('showLoginSuccess');
    if (showLoginSuccess === 'true') {
      setShowSuccessNotification(true);
      sessionStorage.removeItem('showLoginSuccess');
      // Auto-hide after 2 seconds
      setTimeout(() => {
        setShowSuccessNotification(false);
      }, 1000);
    }
  }, []);

  useEffect(() => {
    const connectWebSocket = () => {
      if (ws.current && ws.current.readyState === WebSocket.OPEN) return;

    ws.current = new WebSocket("ws://localhost:8000/ws");

    ws.current.onopen = () => {
        console.log("✅ WebSocket connection established by Dashboard.");
        
        // Start keepalive ping every 30 seconds
        if (pingInterval.current) {
          clearInterval(pingInterval.current);
        }
        pingInterval.current = setInterval(() => {
          if (ws.current && ws.current.readyState === WebSocket.OPEN) {
            ws.current.send("ping");
            console.log("📤 Sent keepalive ping");
          }
        }, 30000); // 30 seconds
    };

    ws.current.onmessage = (event) => {
      try {
          // Handle pong response
          if (event.data === 'pong') {
            console.log("📥 Received keepalive pong");
            return;
          }
          
          // Skip non-JSON messages (plain text commands)
          if (event.data.startsWith('RFID_DETECTED:') || 
              event.data === 'RFID_CLIENT_ACK' ||
              event.data === 'SUCCESS' ||
              event.data === 'OPEN_GATE' ||
              event.data === 'CLOSE_GATE' ||
              event.data.startsWith('RFID_') ||
              !event.data.startsWith('{')) {
            return; // Ignore non-JSON messages
        }
        
        const data = JSON.parse(event.data);
        if (data.stats) {
          setStats(data.stats);
        }
        if (data.latest_scan) {
          if (recognitionTimer.current) {
            clearTimeout(recognitionTimer.current);
          }
          setRecognition(data.latest_scan);
          recognitionTimer.current = setTimeout(() => {
            setRecognition(null);
          }, 4000);
        }
      } catch (error) {
        console.error('Error processing message in Dashboard:', error);
      }
    };

      ws.current.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
      };
      
    ws.current.onclose = () => {
        console.log("⚠️ WebSocket disconnected. Attempting to reconnect...");
      ws.current = null;
        
        // Clear ping interval
        if (pingInterval.current) {
          clearInterval(pingInterval.current);
          pingInterval.current = null;
        }
        
        // Auto-reconnect after 3 seconds
        if (reconnectTimeout.current) {
          clearTimeout(reconnectTimeout.current);
        }
        reconnectTimeout.current = setTimeout(() => {
          console.log("🔄 Reconnecting WebSocket...");
          connectWebSocket();
        }, 3000);
      };
    };

    // Initial connection
    connectWebSocket();

    const intervalId = setInterval(() => setDateTime(new Date().toLocaleString()), 1000);

    return () => {
      clearInterval(intervalId);
      
      // Clean up ping interval
      if (pingInterval.current) {
        clearInterval(pingInterval.current);
      }
      
      // Clean up reconnect timeout
      if (reconnectTimeout.current) {
        clearTimeout(reconnectTimeout.current);
      }
      
      if (ws.current && ws.current.readyState === WebSocket.OPEN) {
        ws.current.close();
      }
      if (recognitionTimer.current) {
        clearTimeout(recognitionTimer.current);
      }
    };
  }, []);

  return (
    <div className="app-wrapper">
      {showSuccessNotification && (
        <div className="login-success-notification">
          <i className="fas fa-check-circle"></i>
          <span>Logged in successfully!</span>
        </div>
      )}
      <Sidebar />
      <div className="main-container">
        {/* The onLogout function is passed down to the Header component */}
        <Header onLogout={onLogout} />

        <AnalyticsDashboard
          stats={stats}
          recognition={recognition}
          dateTime={dateTime}
          onStatsUpdate={handleStatsUpdate}
        />
      </div>
    </div>
  );
}

export default Dashboard;