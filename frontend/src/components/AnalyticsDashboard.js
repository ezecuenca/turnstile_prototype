// FILE: src/components/AnalyticsDashboard.js (DEFINITIVE VERSION - FINAL FIX)

import React from 'react';
import StatCard from './StatCard';
import RecognitionResult from './RecognitionResult';
import './AnalyticsDashboard.css';

function AnalyticsDashboard({ stats, recognition, dateTime }) {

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
        <StatCard icon="fa-clipboard-list" title="TOTAL ENTRIES" value={stats.total_entries ?? 0} type="total" />

        {/* CORRECTED: Now uses stats.students_entered */}
        <StatCard icon="fa-user-graduate" title="TOTAL STUDENTS ENTERED" value={stats.students_entered ?? 0} type="students" />

        {/* CORRECTED: Now uses stats.staff_entered */}
        <StatCard icon="fa-users" title="TOTAL STAFFS ENTERED" value={stats.staff_entered ?? 0} type="staff" />

        <StatCard icon="fa-times-circle" title="FAILED SCANS" value={0} type="failed" />
      </div>

      <div className="result-section">
        <div className="result-area">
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