import React, { useState } from 'react';
import './ForgotPassword.css';

function ForgotPassword({ onBackToLogin }) {
  const [email, setEmail] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [step, setStep] = useState(1); // 1: Email verification, 2: New password

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setMessage('');
    setIsLoading(true);

    try {
      if (step === 1) {
        // Step 1: Email verification
        const formData = new FormData();
        formData.append('email', email);
        
        const response = await fetch('http://localhost:8000/verify-email', {
          method: 'POST',
          body: formData,
        });
        
        if (response.ok) {
          const data = await response.json();
          setMessage(`Email verified successfully! You can now set a new password for ${data.username}.`);
          setStep(2);
        } else {
          const errorData = await response.json();
          setError(errorData.detail || 'Email not found. Please check your email address.');
          return;
        }
      } else if (step === 2) {
        // Step 2: Password reset
        if (newPassword !== confirmPassword) {
          setError('Passwords do not match. Please try again.');
          return;
        }
        if (newPassword.length < 6) {
          setError('Password must be at least 6 characters long.');
          return;
        }
        
        // Call the backend to update the password
        const formData = new FormData();
        formData.append('email', email);
        formData.append('new_password', newPassword);
        
        const response = await fetch('http://localhost:8000/reset-password', {
          method: 'POST',
          body: formData,
        });
        
        if (response.ok) {
          setMessage('Password updated successfully! You can now log in with your new password.');
          // Reset form and go back to login after 3 seconds
          setTimeout(() => {
            onBackToLogin();
          }, 3000);
        } else {
          const errorData = await response.json();
          setError(errorData.detail || 'Failed to update password. Please try again.');
        }
      }
    } catch (err) {
      setError('An error occurred. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <img src="http://localhost:8000/static/images/LogoFSUU.png" alt="FSUU Logo" className="login-logo" />
        
        <div className="forgot-password-header">
          <h2>Reset Password</h2>
          <p>
            {step === 1 
              ? "Enter your email address to verify your account." 
              : "Enter your new password below."
            }
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          {step === 1 ? (
            <div className="input-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                placeholder="Enter your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          ) : (
            <>
              <div className="input-group">
                <label htmlFor="newPassword">New Password</label>
                <div className="password-input-wrapper">
                  <input
                    id="newPassword"
                    type={showNewPassword ? "text" : "password"}
                    placeholder="Enter your new password"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() => setShowNewPassword(!showNewPassword)}
                    aria-label={showNewPassword ? "Hide password" : "Show password"}
                  >
                    {showNewPassword ? "Hide" : "Show"}
                  </button>
                </div>
              </div>
              <div className="input-group">
                <label htmlFor="confirmPassword">Confirm New Password</label>
                <div className="password-input-wrapper">
                  <input
                    id="confirmPassword"
                    type={showConfirmPassword ? "text" : "password"}
                    placeholder="Confirm your new password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    aria-label={showConfirmPassword ? "Hide password" : "Show password"}
                  >
                    {showConfirmPassword ? "Hide" : "Show"}
                  </button>
                </div>
              </div>
            </>
          )}

          {error && <p className="error-message">{error}</p>}
          {message && <p className="success-message">{message}</p>}

          <button type="submit" className="login-btn" disabled={isLoading}>
            {isLoading 
              ? 'Processing...' 
              : step === 1 
                ? 'Verify Email' 
                : 'Update Password'
            }
          </button>

          <button type="button" className="back-btn" onClick={onBackToLogin}>
            Back to Login
          </button>
        </form>
      </div>
    </div>
  );
}

export default ForgotPassword;
