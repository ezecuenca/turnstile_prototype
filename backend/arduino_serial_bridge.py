"""
Arduino Serial Bridge - Connects Arduino RFID/Servo to FastAPI Backend

This script acts as a bridge between:
- Arduino Uno (RFID reader + Servo motor) via USB Serial
- FastAPI Backend (Face Recognition System) via HTTP/WebSocket

Author: Face Recognition Attendance System
Hardware: Arduino Uno + RC522 RFID + SG90 Servo
"""

import serial
import serial.tools.list_ports
import time
import requests
import asyncio
import websockets
import json
import threading
from typing import Optional
import sys

# Configuration
ARDUINO_BAUD_RATE = 115200
BACKEND_URL = "http://localhost:8000"
BACKEND_WS_URL = "ws://localhost:8000/ws"
RECONNECT_DELAY = 5  # seconds
HEARTBEAT_INTERVAL = 10  # seconds

class ArduinoSerialBridge:
    def __init__(self):
        self.serial_port: Optional[serial.Serial] = None
        self.arduino_port: Optional[str] = None
        self.websocket = None
        self.running = False
        self.last_heartbeat = time.time()
        
    def find_arduino_port(self):
        """Auto-detect Arduino COM port"""
        print("🔍 Searching for Arduino...")
        ports = serial.tools.list_ports.comports()
        
        for port in ports:
            # Arduino Uno typically shows up with these identifiers
            if any(keyword in port.description.lower() for keyword in ['arduino', 'ch340', 'usb serial', 'com']):
                print(f"✅ Found potential Arduino on {port.device}: {port.description}")
                return port.device
        
        # If no Arduino-specific port found, list all available ports
        if ports:
            print("\n📋 Available COM ports:")
            for i, port in enumerate(ports, 1):
                print(f"  {i}. {port.device} - {port.description}")
            
            # Ask user to select port
            try:
                choice = int(input("\nEnter port number (or 0 to exit): "))
                if choice == 0:
                    return None
                if 1 <= choice <= len(ports):
                    return ports[choice - 1].device
            except (ValueError, IndexError):
                pass
        
        print("❌ No Arduino found. Please check USB connection.")
        return None
    
    def connect_arduino(self):
        """Connect to Arduino via Serial"""
        if not self.arduino_port:
            self.arduino_port = self.find_arduino_port()
            
        if not self.arduino_port:
            return False
        
        try:
            print(f"🔌 Connecting to Arduino on {self.arduino_port}...")
            self.serial_port = serial.Serial(
                port=self.arduino_port,
                baudrate=ARDUINO_BAUD_RATE,
                timeout=1,
                write_timeout=2  # Prevent indefinite blocking on write
            )
            
            # Wait for Arduino to reset and initialize
            time.sleep(2)
            
            # Clear any initial garbage data
            self.serial_port.reset_input_buffer()
            
            # Test connection with PING
            self.serial_port.write(b"PING\n")
            time.sleep(0.5)
            
            # Read response
            if self.serial_port.in_waiting:
                response = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
                if "PONG" in response:
                    print(f"✅ Arduino connected successfully on {self.arduino_port}")
                    return True
            
            print(f"✅ Arduino connected on {self.arduino_port} (no PONG received, but connection established)")
            return True
            
        except serial.SerialException as e:
            print(f"❌ Failed to connect to Arduino: {e}")
            self.serial_port = None
            return False
    
    def disconnect_arduino(self):
        """Disconnect from Arduino"""
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            print("🔌 Arduino disconnected")
    
    def send_command(self, command: str, max_retries: int = 3):
        """Send command to Arduino with retry logic"""
        if self.serial_port and self.serial_port.is_open:
            for attempt in range(max_retries):
                try:
                    # Clear output buffer if it's getting full
                    if self.serial_port.out_waiting > 50:
                        time.sleep(0.1)  # Brief pause to let Arduino catch up
                    
                    self.serial_port.write(f"{command}\n".encode('utf-8'))
                    print(f"📤 Sent to Arduino: {command}")
                    return True
                    
                except serial.SerialTimeoutException:
                    if attempt < max_retries - 1:
                        print(f"⚠️ Write timeout, retrying ({attempt + 1}/{max_retries})...")
                        time.sleep(0.2)  # Brief delay before retry
                    else:
                        print(f"❌ Write timeout after {max_retries} attempts: {command}")
                        return False
                        
                except Exception as e:
                    print(f"❌ Error sending command to Arduino: {e}")
                    return False
        return False
    
    def read_arduino(self):
        """Read data from Arduino (non-blocking)"""
        if self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting:
                    line = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
                    return line
            except Exception as e:
                print(f"❌ Error reading from Arduino: {e}")
        return None
    
    async def connect_websocket(self):
        """Connect to backend WebSocket"""
        try:
            print(f"🌐 Connecting to backend WebSocket: {BACKEND_WS_URL}")
            self.websocket = await websockets.connect(BACKEND_WS_URL)
            
            # Send connection message
            await self.websocket.send("RFID_CLIENT_CONNECTED")
            print("✅ WebSocket connected to backend")
            return True
        except Exception as e:
            print(f"❌ WebSocket connection failed: {e}")
            return False
    
    async def process_rfid_card(self, card_uid: str):
        """Process RFID card detection"""
        print(f"🆔 RFID Card detected: {card_uid}")
        
        try:
            # Get user data from backend
            response = requests.get(
                f"{BACKEND_URL}/users/by-rfid/{card_uid}",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and data.get('user'):
                    user = data['user']
                    print(f"✅ User found: {user['full_name']} ({user['id_no']})")
                    
                    # Send to WebSocket for frontend notification
                    if self.websocket:
                        message = f"RFID_DETECTED:{card_uid}"
                        await self.websocket.send(message)
                        print(f"📤 Sent to WebSocket: {message}")
                    
                    return user
                else:
                    print(f"⚠️ Unknown RFID card: {card_uid}")
                    self.send_command("FAIL")
            else:
                print(f"❌ Backend error: {response.status_code}")
                self.send_command("FAIL")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Error communicating with backend: {e}")
            self.send_command("FAIL")
        
        return None
    
    async def listen_websocket(self):
        """Listen for messages from backend WebSocket"""
        try:
            async for message in self.websocket:
                print(f"📥 WebSocket message: {message}")
                
                # Parse commands from backend
                if message == "OPEN_GATE":
                    self.send_command("OPEN_GATE")
                elif message == "CLOSE_GATE":
                    self.send_command("CLOSE_GATE")
                elif message == "SUCCESS":
                    self.send_command("SUCCESS")
                elif message == "FAIL":
                    self.send_command("FAIL")
                elif message == "ping":
                    if self.websocket:
                        await self.websocket.send("pong")
                        
        except websockets.exceptions.ConnectionClosed:
            print("⚠️ WebSocket connection closed")
        except Exception as e:
            print(f"❌ WebSocket error: {e}")
    
    async def run(self):
        """Main run loop"""
        self.running = True
        print("\n=== Arduino Serial Bridge Started ===\n")
        
        # Connect to Arduino
        while self.running and not self.connect_arduino():
            print(f"⏳ Retrying Arduino connection in {RECONNECT_DELAY} seconds...")
            await asyncio.sleep(RECONNECT_DELAY)
        
        # Connect to backend WebSocket
        while self.running and not await self.connect_websocket():
            print(f"⏳ Retrying WebSocket connection in {RECONNECT_DELAY} seconds...")
            await asyncio.sleep(RECONNECT_DELAY)
        
        print("\n✅ Bridge fully connected! Monitoring RFID cards...\n")
        
        # Start WebSocket listener in background
        websocket_task = asyncio.create_task(self.listen_websocket())
        
        try:
            # Main loop - read from Arduino
            while self.running:
                # Read Arduino data
                data = self.read_arduino()
                
                if data:
                    print(f"📥 Arduino: {data}")
                    
                    # Parse Arduino messages
                    if data.startswith("RFID:"):
                        card_uid = data.split(":", 1)[1].strip()
                        await self.process_rfid_card(card_uid)
                    
                    elif data.startswith("STATUS:GATE_OPEN"):
                        print("🚪 Gate opened")
                    
                    elif data.startswith("STATUS:GATE_CLOSED"):
                        print("🚪 Gate closed")
                    
                    elif "System Ready" in data:
                        print("✅ Arduino system ready")
                
                # Heartbeat
                if time.time() - self.last_heartbeat > HEARTBEAT_INTERVAL:
                    self.send_command("PING")
                    self.last_heartbeat = time.time()
                
                # Small delay to prevent CPU spinning
                await asyncio.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n⏹️ Shutting down bridge...")
        finally:
            self.running = False
            websocket_task.cancel()
            self.disconnect_arduino()
            if self.websocket:
                await self.websocket.close()
            print("👋 Bridge stopped")

def main():
    """Entry point"""
    print("""
╔══════════════════════════════════════════════════════════╗
║  Face Recognition Attendance System                      ║
║  Arduino Serial Bridge                                   ║
║  Hardware: Arduino Uno + RC522 RFID + SG90 Servo        ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    bridge = ArduinoSerialBridge()
    
    try:
        asyncio.run(bridge.run())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

