import React, { useState, useEffect, useRef } from 'react';
import './RFIDScanner.css';

function RFIDScanner({ onRFIDDetected, onError, onStartScanning, onStopScanning }) {
  const [isScanning, setIsScanning] = useState(false);
  const [lastCardUID, setLastCardUID] = useState(null);
  const [scanStatus, setScanStatus] = useState('Ready to scan');
  const [isConnected, setIsConnected] = useState(false);
  
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const cardResetTimeoutRef = useRef(null);

  useEffect(() => {
    // NO automatic connection here anymore. Only connect when explicitly starting scanner.
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (cardResetTimeoutRef.current) {
        clearTimeout(cardResetTimeoutRef.current);
      }
    };
  }, []);

  const startRFIDScanning = async () => {
    try {
      setIsScanning(true);
      setScanStatus('Connecting to RFID scanner...');
      
      // Start RFID scanner via API
      const response = await fetch('http://localhost:8000/rfid/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        setScanStatus('RFID scanner started - Place card on reader');
        setIsConnected(true);
        
        // Notify parent component that scanning started (to open camera)
        if (onStartScanning) {
          onStartScanning();
        }

        // FIX: Ensure WebSocket is (re-)initialized EVERY time scanning is started
        startRFIDWebSocket();

      } else {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to start RFID scanner');
      }
    } catch (error) {
      console.error('Error starting RFID scanner:', error);
      setScanStatus('Failed to start RFID scanner');
      setIsScanning(false);
      if (onError) onError(error.message);
    }
  };

  const stopRFIDScanning = async () => {
    try {
      // Stop RFID scanner via API
      await fetch('http://localhost:8000/rfid/stop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      // Close WebSocket connection
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
      
      // Clear reconnect timeout
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
      
      // Clear card reset timeout
      if (cardResetTimeoutRef.current) {
        clearTimeout(cardResetTimeoutRef.current);
        cardResetTimeoutRef.current = null;
      }
      
      setIsScanning(false);
      setIsConnected(false);
      setScanStatus('RFID scanner stopped - Click Start to scan again');
      setLastCardUID(null);
      
      // Notify parent component to close camera and reset
      if (onStopScanning) {
        onStopScanning();
      }
    } catch (error) {
      console.error('Error stopping RFID scanner:', error);
    }
  };

  const startRFIDWebSocket = () => {
    // Close existing WebSocket if any
    if (wsRef.current) {
      wsRef.current.close();
    }
    
    const ws = new WebSocket('ws://localhost:8000/ws');
    wsRef.current = ws;
    
    ws.onopen = () => {
      console.log('🔗 RFID WebSocket connected');
      setIsConnected(true);
      setScanStatus('RFID WebSocket connected - Start scanner to detect cards');
      
      // Send a test message to verify connection
      ws.send('RFID_CLIENT_CONNECTED');
    };
    
    ws.onmessage = async (event) => {
      const message = event.data;
      console.log('📨 WebSocket message:', message);
      
      if (message.startsWith('RFID_DETECTED:')) {
        const cardUID = message.split(':')[1];
        console.log('🆔 RFID Card detected via WebSocket:', cardUID);
        
        if (cardUID && cardUID !== lastCardUID) {
          setLastCardUID(cardUID);
          
          // Clear any existing reset timeout
          if (cardResetTimeoutRef.current) {
            clearTimeout(cardResetTimeoutRef.current);
            cardResetTimeoutRef.current = null;
          }
          
          // Get user data for this RFID UID
          try {
            const userResponse = await fetch(`http://localhost:8000/users/by-rfid/${cardUID}`);
            if (userResponse.ok) {
              const userData = await userResponse.json();
              if (userData.success && userData.user) {
                setScanStatus(`Card detected: ${userData.user.full_name}`);
                if (onRFIDDetected) {
                  console.log('🎉 Calling onRFIDDetected with:', userData.user);
                  onRFIDDetected({
                    rfid_uid: cardUID,
                    user: userData.user
                  });
                }
                
                // FIX: Reset lastCardUID after 1.5 seconds to allow same card to be scanned again
                cardResetTimeoutRef.current = setTimeout(() => {
                  console.log('🔄 Resetting lastCardUID to allow re-scanning same card');
                  setLastCardUID(null);
                  cardResetTimeoutRef.current = null;
                }, 1500);
                
              } else {
                setScanStatus(`Unknown card: ${cardUID}`);
              }
            }
          } catch (error) {
            console.error('Error fetching user data:', error);
            setScanStatus(`Error processing card: ${cardUID}`);
          }
        }
      } else if (message === 'ping') {
        // Respond to ping to keep connection alive
        ws.send('pong');
      }
    };
    
    ws.onclose = () => {
      console.log('🔌 RFID WebSocket disconnected');
      setIsConnected(false);
      setScanStatus('RFID scanner disconnected');
      
      // Attempt to reconnect if still scanning
      if (isScanning && !reconnectTimeoutRef.current) {
        reconnectTimeoutRef.current = setTimeout(() => {
          if (isScanning) {
            reconnectTimeoutRef.current = null;
            startRFIDWebSocket();
          }
        }, 3000);
      }
    };
    
    ws.onerror = (error) => {
      console.error('❌ RFID WebSocket error:', error);
      setIsConnected(false);
      setScanStatus('RFID WebSocket error');
    };
  };

  return (
    <div className="rfid-scanner">
      <div className="rfid-controls">
        {!isScanning ? (
          <button 
            className="btn btn-primary"
            onClick={startRFIDScanning}
            disabled={isScanning}
          >
             Start RFID Scanner
          </button>
        ) : (
          <button 
            className="btn btn-danger"
            onClick={stopRFIDScanning}
            disabled={!isScanning}
          >
            🛑 Stop RFID Scanner
          </button>
        )}
      </div>
    </div>
  );
}

export default RFIDScanner;

