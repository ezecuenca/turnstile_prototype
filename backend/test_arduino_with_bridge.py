"""
Test Arduino responses through the running bridge
This reads what Arduino sends back
"""

import serial
import time

# Your Arduino port from bridge output
ARDUINO_PORT = "COM3"
BAUD_RATE = 115200

print("\n" + "="*60)
print("Arduino Response Monitor")
print("This will show what Arduino is saying back")
print("="*60 + "\n")

print(f"⚠️  Make sure arduino_serial_bridge.py is STOPPED first!")
input("Press Enter to continue...")

try:
    print(f"\n📡 Connecting to {ARDUINO_PORT}...")
    ser = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
    print("✅ Connected!")
    
    # Wait for Arduino boot
    print("⏱️  Waiting 2 seconds for Arduino to boot...")
    time.sleep(2)
    
    # Check for startup messages
    print("\n📨 Arduino startup messages:")
    print("-" * 60)
    startup_found = False
    while ser.in_waiting:
        msg = ser.readline().decode('utf-8', errors='ignore').strip()
        if msg:
            print(f"   {msg}")
            startup_found = True
    
    if not startup_found:
        print("   ⚠️  No startup messages!")
        print("   This means Arduino code is NOT running!")
        print("\n❌ PROBLEM FOUND: Arduino code not uploaded!")
        print("\nFIX:")
        print("   1. Open Arduino IDE")
        print("   2. Open: backend/arduino_rfid_servo.ino")
        print("   3. Tools → Board → Arduino Uno")
        print("   4. Tools → Port → COM3")
        print("   5. Click Upload (→)")
        print("   6. Wait for 'Done uploading'")
        print("   7. Run this test again")
        ser.close()
        exit()
    
    # Test commands
    print("\n" + "="*60)
    print("TESTING COMMANDS")
    print("="*60)
    
    tests = [
        ("PING", "Should respond with PONG"),
        ("SUCCESS", "Green LED should turn ON"),
        ("FAIL", "Red LED should BLINK 3x"),
        ("OPEN_GATE", "Servo should move to 0°"),
    ]
    
    for cmd, description in tests:
        print(f"\n🧪 Test: {cmd}")
        print(f"   Expected: {description}")
        print(f"   Sending: {cmd}")
        
        # Send command
        ser.write(f"{cmd}\n".encode('utf-8'))
        time.sleep(1)
        
        # Read responses
        print("   Responses:")
        response_found = False
        while ser.in_waiting:
            msg = ser.readline().decode('utf-8', errors='ignore').strip()
            if msg:
                print(f"      📨 {msg}")
                response_found = True
        
        if not response_found:
            print("      ⚠️  No response!")
        
        time.sleep(1)
    
    ser.close()
    
    print("\n" + "="*60)
    print("Test Complete!")
    print("="*60)
    
    print("\n📋 Results:")
    print("   If you saw responses → Arduino code is working! ✅")
    print("   If NO responses → Arduino code not uploaded ❌")
    print("\n   If hardware didn't move → Check wiring")
    
except serial.SerialException as e:
    print(f"\n❌ Cannot connect: {e}")
    print("\nIs arduino_serial_bridge.py still running?")
    print("Stop it first (Ctrl+C) then run this test!")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n")

