import React from 'react';
import StatCard from './StatCard';
import RecognitionResult from './RecognitionResult';
import './AnalyticsDashboard.css';

function AnalyticsDashboard({ stats, recognition, onExport, dateTime }) {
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
          {/* This now only renders the RecognitionResult component inside */}
          <RecognitionResult recognition={recognition} />
        </div>
      </div>
    </div>
  );
}

export default AnalyticsDashboard;