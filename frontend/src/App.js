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
        {/* This route will handle the logic of showing the dashboard or redirecting */}
        <Route path="/" element={<PrivateOutlet />} />

        {/* Route 3: Catch-all */}
        {/* If user types any other URL, redirect them to the main page */}
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Router>
  );
}

// Helper component to allow Login.js to navigate
function LoginWithNavigation() {
    const navigate = useNavigate();
    const handleLoginSuccess = () => {
        // On successful login, navigate to the main dashboard page
        navigate('/');
    };
    return <Login onLoginSuccess={handleLoginSuccess} />;
}

export default App;