#!/usr/bin/env python3
"""
Test RFID Integration with Face Recognition
"""

import time
from rfid_scanner import RFIDScanner

def test_rfid_with_card():
    """Test RFID scanner with card detection"""
    
    def on_card_detected(uid: str):
        print(f"🎉 CARD DETECTED: {uid}")
        
        # Simulate face recognition process
        print(f"🎥 Starting face recognition for card: {uid}")
        print("   (In real system, this would capture and verify face)")
        
        # Simulate processing time
        time.sleep(2)
        print(f"✅ Process completed for card: {uid}")
    
    print("🚀 RFID + Face Recognition Integration Test")
    print("=" * 50)
    print("📋 Place an RFID card on the reader to test...")
    print("   The system will:")
    print("   1. Detect RFID card")
    print("   2. Start face recognition")
    print("   3. Verify face matches card")
    print("   4. Log attendance")
    print()
    print("Press Ctrl+C to stop")
    print()
    
    scanner = RFIDScanner(on_card_detected=on_card_detected)
    
    try:
        if scanner.start_scanning():
            print("✅ RFID scanner started successfully!")
            print("🔄 Waiting for cards...")
            
            while True:
                time.sleep(1)
                
        else:
            print("❌ Failed to start RFID scanner")
            print("💡 Make sure:")
            print("   - RFID reader is connected")
            print("   - A card is placed on the reader")
            print("   - Drivers are installed")
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping RFID scanner...")
        scanner.stop_scanning()
        print("✅ Test completed")

if __name__ == "__main__":
    test_rfid_with_card()
