// FILE: src/components/Login.js

import React, { useState } from 'react';
import './Login.css';
import ForgotPassword from './ForgotPassword';

// This component now receives a prop called `onLoginSuccess`
function Login({ onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [showForgotPassword, setShowForgotPassword] = useState(false);

  const handleLogin = async (event) => {
    event.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      // API call to the backend's /token endpoint
      const response = await fetch('http://localhost:8000/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({
          username: username,
          password: password,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        // Login successful!
        // 1. Store the access token in the browser's local storage.
        localStorage.setItem('accessToken', data.access_token);
        // 2. Set flag to show success notification in Dashboard
        sessionStorage.setItem('showLoginSuccess', 'true');
        // 3. Redirect immediately
        onLoginSuccess();
      } else {
        // Handle login errors from the backend
        const errorData = await response.json();
        setError(errorData.detail || 'Failed to login. Please try again.');
      }
    } catch (err) {
      setError('Could not connect to the server. Please check the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleForgotPassword = () => {
    setShowForgotPassword(true);
  };

  const handleBackToLogin = () => {
    setShowForgotPassword(false);
  };

  if (showForgotPassword) {
    return <ForgotPassword onBackToLogin={handleBackToLogin} />;
  }

  return (
    <div className="login-container">
      <div className="login-box">
        <img src="http://localhost:8000/static/images/LogoFSUU.png" alt="FSUU Logo" className="login-logo" />
        <form onSubmit={handleLogin}>
          <div className="input-group">
            <label htmlFor="username">Username or Email</label>
            <input
              id="username"
              type="text"
              placeholder="Type your username or email"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div className="input-group">
            <label htmlFor="password">Password</label>
            <div className="password-input-wrapper">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                placeholder="Type your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
          </div>
          {error && <p className="error-message">{error}</p>}
          <button type="button" className="forgot-password" onClick={handleForgotPassword}>Forgot Password?</button>
          <button type="submit" className="login-btn" disabled={isLoading}>
            {isLoading ? 'Logging In...' : 'Log In'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default Login;