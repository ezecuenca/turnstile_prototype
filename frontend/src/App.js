// FILE: src/App.js (FINAL, CORRECTED VERSION)

import { useState, useEffect, useRef } from 'react';
import './App.css';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import AnalyticsDashboard from './components/AnalyticsDashboard';

function App() {
  const [stats, setStats] = useState({
    total_entries: 0,
    students_entered: 0,
    staff_entered: 0,
    failed_scans: 0,
  });
  const [recognition, setRecognition] = useState(null);
  const [dateTime, setDateTime] = useState(new Date().toLocaleString());

  const ws = useRef(null);
  const recognitionTimer = useRef(null);

  useEffect(() => {
    // This logic ensures only one connection is ever made.
    if (ws.current) {
      return;
    }

    ws.current = new WebSocket("ws://localhost:8000/ws");

    ws.current.onopen = () => console.log("WebSocket connection established by App.js.");

    ws.current.onmessage = (event) => {
      try {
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
        console.error('Error processing message in App.js:', error);
      }
    };

    ws.current.onerror = (error) => console.error('WebSocket error in App.js:', error);
    ws.current.onclose = () => {
      console.log('WebSocket connection closed.');
      ws.current = null; // Clear the ref on close
    };

    const intervalId = setInterval(() => setDateTime(new Date().toLocaleString()), 1000);

    // Cleanup function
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
        <Header />
        {/* Pass all state down as props */}
        <AnalyticsDashboard
          stats={stats}
          recognition={recognition}
          dateTime={dateTime}
        />
      </div>
    </div>
  );
}

export default App;