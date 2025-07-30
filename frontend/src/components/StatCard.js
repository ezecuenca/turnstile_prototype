import React from 'react';
import './StatCard.css'; // Import the dedicated stylesheet

function StatCard({ icon, title, value, type }) {
  // We combine the base class with the specific type class
  const iconClassName = `card-icon ${type}`;

  return (
    <div className="card">
      <div className={iconClassName}>
        <i className={`fas ${icon}`}></i>
      </div>
      <div className="text">
        <h3>{title}</h3>
        <p>{value}</p>
      </div>
    </div>
  );
}

export default StatCard;