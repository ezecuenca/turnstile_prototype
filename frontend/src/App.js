// FILE: src/App.js (FINAL, CORRECTED ROUTING)

import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import './App.css';

import Login from './components/Login';
import Dashboard from './components/Dashboard';

// This is a special component that manages the "logged in" view
function PrivateOutlet() {
  const isAuthenticated = !!localStorage.getItem('accessToken');
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem('accessToken');
    // After logging out, navigate back to the login page
    navigate('/login');
  };

  // If the user is authenticated, show the Dashboard.
  // Otherwise, redirect them to the login page.
  // If the user is authenticated, show the Dashboard.
  // Otherwise, redirect them to the login page.
  return isAuthenticated ? <Dashboard onLogout={handleLogout} /> : <Navigate to="/login" />;
}


function App() {
  return (
    <Router>
      <Routes>
        {/* Route 1: The Login Page */}
        {/* We need to allow the user to navigate away from login after success */}
        <Route path="/login" element={<LoginWithNavigation />} />

        {/* Route 2: The Main Dashboard (Protected) */}
        <Route path="/dashboard" element={<PrivateOutlet />} />

        {/* Route 3: Default route - redirect to login */}
        <Route path="/" element={<Navigate to="/login" />} />

        {/* Route 4: Catch-all */}
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </Router>
  );
}

// Helper component to allow Login.js to navigate
function LoginWithNavigation() {
    const navigate = useNavigate();
    const handleLoginSuccess = () => {
        // On successful login, navigate to the dashboard
        navigate('/dashboard');
    };
    return <Login onLoginSuccess={handleLoginSuccess} />;
}

export default App;