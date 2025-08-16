// src/components/AnalyticsDashboard.js

import React, { useState, useEffect } from 'react'; // Import useState and useEffect
import StatCard from './StatCard';
import RecognitionResult from './RecognitionResult';
import './AnalyticsDashboard.css';

// This is the component that will now manage its own state
function AnalyticsDashboard() {
  // --- STATE MANAGEMENT ---
  // State for the statistics (counts of entries, students, etc.)
  const [stats, setStats] = useState({
    total_entries: 0,
    students_entered: 0,
    staff_entered: 0,
    failed_scans: 0,
  });

  // State for the most recent successful recognition event
  const [recognition, setRecognition] = useState(null);

  // State for the current date and time
  const [dateTime, setDateTime] = useState(new Date().toLocaleString());

  // --- WEBSOCKET CONNECTION LOGIC ---
  useEffect(() => {
    // This effect runs once when the component is first rendered
    const ws = new WebSocket('ws://localhost:8000/ws');

    ws.onopen = () => {
      console.log('Successfully connected to WebSocket server.');
    };

    ws.onmessage = (event) => {
      // This function is triggered every time the backend sends data
      try {
        const data = JSON.parse(event.data);
        console.log("Received data from backend:", data);

        // --- UPDATE RECOGNITION STATE ---
        // Assuming the backend sends the most recent scan as the first item
        if (data.latest_scan) {
          setRecognition(data.latest_scan);
        } else {
            // If no one is recognized, clear the previous result
            setRecognition(null);
        }

        // --- UPDATE STATS STATE ---
        if (data.stats) {
          setStats(data.stats);
        }

      } catch (error) {
        console.error('Error processing message from backend:', error);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket connection closed.');
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    // --- REAL-TIME CLOCK ---
    const timer = setInterval(() => {
        setDateTime(new Date().toLocaleString());
    }, 1000);


    // --- CLEANUP ---
    // This function runs when the component is removed from the screen
    return () => {
      ws.close(); // Close the WebSocket connection
      clearInterval(timer); // Stop the clock timer
    };
  }, []); // The empty dependency array [] ensures this effect runs only once


  const onExport = () => {
    // Add your export logic here
    console.log("Export button clicked!");
  };

  // --- RENDER THE COMPONENT ---
  return (
    <div className="main-content">
      <div className="analytics-header">
        <div className="analytics-header-top">
          <h1>ANALYTICS</h1>
          <div className="actions">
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

      <div className="stat-cards">
        <StatCard icon="fa-clipboard-list" title="Total Entries" value={stats.total_entries} type="total" />
        <StatCard icon="fa-user-graduate" title="Total Students Entered" value={stats.students_entered} type="students" />
        <StatCard icon="fa-users" title="Total Staffs Entered" value={stats.staff_entered} type="staff" />
        <StatCard icon="fa-times-circle" title="Failed Scans" value={stats.failed_scans} type="failed" />
      </div>

      <div className="result-section">
        <div className="result-area">
          {/* Now pass the state to the child component */}
          {recognition ? (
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