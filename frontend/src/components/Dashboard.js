// FILE: src/components/Dashboard.js

import React, { useState, useEffect, useRef } from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import AnalyticsDashboard from './AnalyticsDashboard';

// This component now receives the `onLogout` function as a prop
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
  const ws = useRef(null);
  const recognitionTimer = useRef(null);

  useEffect(() => {
    if (ws.current) return;

    ws.current = new WebSocket("ws://localhost:8000/ws");

    ws.current.onopen = () => {
      console.log("WebSocket connection established by Dashboard.");
      // Only start live recognition if you want it
      // ws.current.send("START_RECOGNITION"); // Uncomment this line to enable live monitoring
    };

    ws.current.onmessage = (event) => {
      try {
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

    ws.current.onerror = (error) => console.error('WebSocket error:', error);
    ws.current.onclose = () => {
      ws.current = null;
    };

    const intervalId = setInterval(() => setDateTime(new Date().toLocaleString()), 1000);

    return () => {
      clearInterval(intervalId);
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