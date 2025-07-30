import React, { useState, useEffect, useRef } from 'react';
import './Header.css';

function Header() {
  // 1. State to manage dropdown visibility
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef(null); // Ref to detect clicks outside

  // 2. Function to toggle the dropdown
  const toggleDropdown = () => {
    setIsDropdownOpen(!isDropdownOpen);
  };

  // 3. Function to handle logout
  const handleLogout = () => {
    console.log("Logout clicked!");
    // In a real app, you would add logout logic here (e.g., clear tokens, redirect)
    setIsDropdownOpen(false); // Close dropdown after action
  };

  // 4. Effect to close dropdown if clicked outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false);
      }
    };
    // Add event listener when the component mounts
    document.addEventListener("mousedown", handleClickOutside);
    // Remove event listener on cleanup
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [dropdownRef]);


  return (
    <div className="top-bar">
      <div className="logo-text">LOGO</div>

      {/* The user section now needs a ref for the click-outside-to-close logic */}
      <div className="user-section" ref={dropdownRef}>
        <div className="user-profile"><i className="fas fa-user"></i></div>
        {/* The button now triggers our toggle function */}
        <button className="dropdown-btn" onClick={toggleDropdown}>
          ▼
        </button>

        {/* 5. Conditionally render the dropdown menu */}
        {isDropdownOpen && (
          <div className="dropdown-menu">
            <button className="dropdown-item" onClick={handleLogout}>
              <i className="fas fa-sign-out-alt"></i> Logout
            </button>
            {/* You could add more items here if needed */}
            {/* <button className="dropdown-item">Settings</button> */}
          </div>
        )}
      </div>
    </div>
  );
}

export default Header;