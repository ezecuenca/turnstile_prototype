// FILE: src/components/Header.js

import React, { useState, useEffect, useRef } from 'react';
import './Header.css'; // This now correctly uses your existing CSS file
import LogoutModal from './LogoutModal';

// The component receives the onLogout function from its parent (Dashboard.js)
function Header({ onLogout }) {
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const [showLogoutModal, setShowLogoutModal] = useState(false);
  const dropdownRef = useRef(null); // Used to detect clicks outside the dropdown

  // Toggles the dropdown menu's visibility
  const toggleDropdown = () => {
    setIsDropdownOpen(!isDropdownOpen);
  };

  // Handles the logout process
  const handleLogout = () => {
    setShowLogoutModal(true);
    setIsDropdownOpen(false);
  };

  const handleLogoutConfirm = () => {
    console.log("Logout confirmed!");
    setShowLogoutModal(false);
    onLogout();
  };

  const handleLogoutCancel = () => {
    console.log("Logout cancelled.");
    setShowLogoutModal(false);
  };

  // This effect hook handles closing the dropdown when clicking outside of it
  useEffect(() => {
    const handleClickOutside = (event) => {
      // Check if the click is outside the user-section div
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false);
      }
    };
    // Add the event listener when the component mounts
    document.addEventListener("mousedown", handleClickOutside);
    // Clean up the event listener when the component unmounts
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [dropdownRef]);


  return (
    // This JSX now uses your exact class names: 'top-bar', 'logo-text', etc.
    <>
      <div className="top-bar">
        <img src="http://localhost:8000/static/images/FSUUlogo2.png" alt="FSUU Logo" className="header-logo" />

        <div className="user-section" ref={dropdownRef}>
          <div className="user-profile">
              <i className="fas fa-user"></i>
          </div>
          <button className={`dropdown-btn ${isDropdownOpen ? 'open' : ''}`} onClick={toggleDropdown}>
            <i className="fas fa-chevron-down"></i>
          </button>

          {/* The dropdown menu is only rendered if isDropdownOpen is true */}
          {isDropdownOpen && (
            <div className="dropdown-menu">
              <button className="dropdown-item" onClick={handleLogout}>
                <i className="fas fa-sign-out-alt"></i> Logout
              </button>
            </div>
          )}
        </div>
      </div>

      <LogoutModal 
        isOpen={showLogoutModal}
        onConfirm={handleLogoutConfirm}
        onCancel={handleLogoutCancel}
      />
    </>
  );
}

export default Header;