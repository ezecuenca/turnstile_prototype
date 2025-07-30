import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App'; // It imports your main App component
import reportWebVitals from './reportWebVitals';

// This line finds the <div id="root"> in your public/index.html file
const root = ReactDOM.createRoot(document.getElementById('root'));

// This line tells React to render your entire <App> component inside that div
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();