#!/usr/bin/env python3
"""
Test RFID Scanner with Card Placement Instructions
"""

import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time

def test_rfid_with_instructions():
    """Test RFID with clear card placement instructions"""
    
    print("🔍 RFID Scanner Test with Card Placement")
    print("=" * 50)
    
    # Get readers
    reader_list = readers()
    if not reader_list:
        print("❌ No RFID readers found!")
        return
    
    print(f"✅ Found {len(reader_list)} reader(s)")
    
    # Use PICC reader
    reader = None
    for r in reader_list:
        if "PICC" in str(r):
            reader = r
            break
    
    if not reader:
        reader = reader_list[0]
    
    print(f"🎯 Using reader: {reader}")
    
    print("\n📋 IMPORTANT INSTRUCTIONS:")
    print("   1. Place your RFID card on the reader NOW")
    print("   2. Keep the card on the reader")
    print("   3. Press Enter when card is in place")
    print()
    
    input("Press Enter when card is placed on reader...")
    
    try:
        print("\n🔄 Attempting to connect...")
        connection = reader.createConnection()
        connection.connect()
        print("✅ Connected to reader!")
        
        print("\n🔄 Reading card...")
        
        # Try to read card
        command = [0xFF, 0xCA, 0x00, 0x00, 0x00]
        response, sw1, sw2 = connection.transmit(command)
        
        print(f"Response: {toHexString(response) if response else 'Empty'}")
        print(f"Status: {sw1:02X} {sw2:02X}")
        
        if sw1 == 0x90 and sw2 == 0x00 and response:
            uid_hex = ''.join([f'{b:02X}' for b in response[:4]])
            print(f"\n🎉 CARD DETECTED!")
            print(f"   UID: {uid_hex}")
            print(f"   Decimal: {int(uid_hex, 16)}")
            
            # Show which user this card belongs to
            print(f"\n👤 This card belongs to:")
            if uid_hex == "9F122DFC":
                print("   Patricia Wannie Perez (Student)")
            elif uid_hex == "BFC40EFC":
                print("   Nino Lucido (Student)")
            elif uid_hex == "7FD61EFC":
                print("   Ezekiel Cuenca (Staff)")
            elif uid_hex == "BFB630FC":
                print("   Armandy Bollozos (Staff)")
            else:
                print("   Unknown user (not in database)")
            
            print(f"\n🌐 API endpoint test:")
            print(f"   GET /users/by-rfid/{uid_hex}")
            print(f"   This would return user data for face recognition")
            
            print(f"\n✅ RFID Scanner is working correctly!")
            print(f"   You can now use this in your dashboard.")
            
        else:
            print("\n❌ No card detected or card read failed")
            print(f"   Status: {sw1:02X} {sw2:02X}")
            print("   Make sure card is properly placed on reader")
        
        connection.disconnect()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("   Make sure:")
        print("   - Card is on the reader")
        print("   - Reader is connected")
        print("   - Drivers are installed")
    
    print("\n✅ Test completed")

if __name__ == "__main__":
    test_rfid_with_instructions()
