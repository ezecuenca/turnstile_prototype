import { useState, useEffect } from 'react';
import './App.css'; // Imports the main layout styles

// Import all our components
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import AnalyticsDashboard from './components/AnalyticsDashboard';

function App() {
  // --- STATE MANAGEMENT ---
  const [stats, setStats] = useState({
    total_entries: 0,
    students_entered: 0,
    staff_entered: 0,
    failed_scans: 0,
  });
  const [recognition, setRecognition] = useState(null);
  const [dateTime, setDateTime] = useState('');
  const [auditLog, setAuditLog] = useState([]); // New state to store the log

  // --- DATA FETCHING & LOGIC ---
  useEffect(() => {
    // WebSocket Connection
    const ws = new WebSocket("ws://localhost:8000/ws");
    ws.onopen = () => console.log("WebSocket connection established.");
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === 'recognition') {
        const recognitionData = message.data;
        setRecognition(recognitionData);
        setTimeout(() => setRecognition(null), 5000);

        // Add the new recognition to our log
        const newLogEntry = {
          ...recognitionData,
          timestamp: new Date().toISOString(),
        };
        setAuditLog(prevLog => [...prevLog, newLogEntry]);

      } else if (message.type === 'analytics_update') {
        setStats(message.data);
      }
    };
    ws.onerror = (error) => console.error('WebSocket error:', error);
    ws.onclose = () => console.log('WebSocket connection closed');

    // Date/Time updater
    const updateDateTime = () => {
      const now = new Date();
      const time = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', hour12: true });
      const date = now.toLocaleDateString([], { weekday: 'short', month: 'short', day: 'numeric' });
      setDateTime(`${time} ${date}`);
    };
    updateDateTime();
    const intervalId = setInterval(updateDateTime, 60000);

    // Cleanup function
    return () => {
      ws.close();
      clearInterval(intervalId);
    };
  }, []);

  // --- EXPORT FUNCTION ---
  const handleExport = () => {
    if (auditLog.length === 0) {
      alert("No log data to export.");
      return;
    }

    const headers = ['Timestamp', 'Full Name', 'ID No', 'Type'];
    const csvRows = auditLog.map(log => {
      const timestamp = new Date(log.timestamp).toLocaleString();
      const name = `"${log.full_name}"`; // Use quotes to handle potential commas in names
      const id = log.id_no;
      const type = log.type;
      return [timestamp, name, id, type].join(',');
    });

    const csvString = [headers.join(','), ...csvRows].join('\n');
    const blob = new Blob([csvString], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');

    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', 'audit_log.csv');
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // --- RENDER ---
  return (
    <div className="app-wrapper">
      <Sidebar />
      <div className="main-container">
        <Header />
        <AnalyticsDashboard
          stats={stats}
          recognition={recognition}
          onExport={handleExport} // Pass the export function as a prop
          dateTime={dateTime}
        />
      </div>
    </div>
  );
}

export default App;