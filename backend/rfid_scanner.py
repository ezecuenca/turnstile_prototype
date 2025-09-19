#!/usr/bin/env python3
"""
RFID Scanner Service for Real-time Card Detection
Integrates with face recognition system
"""

import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time
import threading
from typing import Optional, Callable
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RFIDScanner:
    """Real-time RFID card scanner with callback support"""
    
    def __init__(self, on_card_detected: Optional[Callable[[str], None]] = None):
        self.on_card_detected = on_card_detected
        self.is_scanning = False
        self.scan_thread = None
        self.reader = None
        self.connection = None
        self.last_card_uid = None
        self.last_scan_time = 0
        self.card_cooldown = 2.0  # 2 seconds cooldown between same card scans
        
    def find_best_reader(self):
        """Find the best available RFID reader"""
        try:
            reader_list = readers()
            
            if not reader_list:
                logger.error("❌ No RFID readers found!")
                return None
            
            logger.info(f"✅ Found {len(reader_list)} reader(s)")
            
            # Prefer SAM or PICC reader
            for reader in reader_list:
                reader_name = str(reader)
                if "SAM" in reader_name or "PICC" in reader_name:
                    logger.info(f"🎯 Selected reader: {reader_name}")
                    return reader
            
            # Fallback to first available reader
            logger.info(f"🎯 Using first available reader: {reader_list[0]}")
            return reader_list[0]
            
        except Exception as e:
            logger.error(f"❌ Error finding readers: {e}")
            return None
    
    def connect_to_reader(self):
        """Connect to the RFID reader"""
        try:
            self.reader = self.find_best_reader()
            if not self.reader:
                return False
            
            # Don't connect immediately - wait for card to be present
            logger.info("✅ Reader found, waiting for card...")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error finding reader: {e}")
            return False
    
    def read_card_uid(self) -> Optional[str]:
        """Read the UID from a placed card"""
        try:
            # Create connection if not exists
            if not self.connection:
                try:
                    self.connection = self.reader.createConnection()
                    self.connection.connect()
                except Exception as e:
                    # Card not present yet
                    return None
            
            # Use the Get Card UID command that worked in our tests
            command = [0xFF, 0xCA, 0x00, 0x00, 0x00]
            response, sw1, sw2 = self.connection.transmit(command)
            
            if sw1 == 0x90 and sw2 == 0x00 and response:
                # Convert response to hex string
                uid_hex = ''.join([f'{b:02X}' for b in response[:4]])
                return uid_hex
            else:
                return None
                
        except Exception as e:
            # Connection lost or card removed
            if self.connection:
                try:
                    self.connection.disconnect()
                except:
                    pass
                self.connection = None
            return None
    
    def scan_worker(self):
        """Worker thread for continuous card scanning"""
        logger.info("🔄 RFID scanner started - waiting for cards...")
        
        while self.is_scanning:
            try:
                current_time = time.time()
                card_uid = self.read_card_uid()
                
                if card_uid:
                    # Check cooldown to prevent duplicate scans
                    if (card_uid != self.last_card_uid or 
                        current_time - self.last_scan_time > self.card_cooldown):
                        
                        logger.info(f"🆔 Card detected: {card_uid}")
                        self.last_card_uid = card_uid
                        self.last_scan_time = current_time
                        
                        # Call the callback function
                        if self.on_card_detected:
                            try:
                                self.on_card_detected(card_uid)
                            except Exception as e:
                                logger.error(f"❌ Error in card callback: {e}")
                
                time.sleep(0.5)  # Check every 500ms to avoid excessive CPU usage
                
            except Exception as e:
                logger.error(f"❌ Error in scan worker: {e}")
                time.sleep(1)  # Wait longer on error
        
        logger.info("🛑 RFID scanner stopped")
    
    def start_scanning(self):
        """Start the RFID scanning process"""
        if self.is_scanning:
            logger.warning("⚠️ RFID scanner is already running")
            return False
        
        if not self.connect_to_reader():
            logger.error("❌ Failed to connect to RFID reader")
            return False
        
        self.is_scanning = True
        self.scan_thread = threading.Thread(target=self.scan_worker, daemon=True)
        self.scan_thread.start()
        
        logger.info("🚀 RFID scanning started")
        return True
    
    def stop_scanning(self):
        """Stop the RFID scanning process"""
        if not self.is_scanning:
            logger.warning("⚠️ RFID scanner is not running")
            return False
        
        self.is_scanning = False
        
        if self.scan_thread:
            self.scan_thread.join(timeout=2)
        
        if self.connection:
            try:
                self.connection.disconnect()
                logger.info("🔌 Disconnected from RFID reader")
            except:
                pass
        
        logger.info("🛑 RFID scanning stopped")
        return True
    
    def get_status(self) -> dict:
        """Get current scanner status"""
        return {
            "is_scanning": self.is_scanning,
            "reader_connected": self.connection is not None,
            "reader_name": str(self.reader) if self.reader else None,
            "last_card_uid": self.last_card_uid,
            "last_scan_time": self.last_scan_time
        }

# Test function
def test_rfid_scanner():
    """Test the RFID scanner with a simple callback"""
    def on_card_detected(uid: str):
        print(f"🎉 CARD DETECTED: {uid}")
    
    scanner = RFIDScanner(on_card_detected=on_card_detected)
    
    try:
        print("🔄 Starting RFID scanner test...")
        print("📋 Place cards on the reader to test...")
        print("Press Ctrl+C to stop")
        
        if scanner.start_scanning():
            while True:
                time.sleep(1)
        else:
            print("❌ Failed to start RFID scanner")
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping RFID scanner...")
        scanner.stop_scanning()
        print("✅ Test completed")

if __name__ == "__main__":
    test_rfid_scanner()
