"""
Direct Arduino Communication Test
Tests if Arduino is receiving and responding to commands
"""

import serial
import serial.tools.list_ports
import time
import sys

def find_arduino_port():
    """Auto-detect Arduino COM port"""
    print("🔍 Searching for Arduino...")
    ports = serial.tools.list_ports.comports()
    
    for port in ports:
        print(f"   Found: {port.device} - {port.description}")
        if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
            print(f"✅ Arduino detected on {port.device}")
            return port.device
    
    # If not found, list all ports for manual selection
    if ports:
        print("\n⚠️ Arduino not auto-detected. Available ports:")
        for i, port in enumerate(ports):
            print(f"   {i+1}. {port.device} - {port.description}")
        
        choice = input("\nEnter port number (or full COM port name): ").strip()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(ports):
                return ports[idx].device
        else:
            return choice
    
    return None

def test_arduino_communication():
    """Test direct communication with Arduino"""
    
    print("\n" + "="*60)
    print("Arduino Direct Communication Test")
    print("="*60 + "\n")
    
    # Find Arduino port
    port = find_arduino_port()
    
    if not port:
        print("❌ No Arduino found!")
        print("\nTroubleshooting:")
        print("  1. Is Arduino plugged in via USB?")
        print("  2. Is the correct driver installed?")
        print("  3. Is Arduino Serial Monitor closed?")
        return False
    
    print(f"\n📡 Attempting to connect to {port}...")
    
    try:
        # Open serial connection
        ser = serial.Serial(port, 115200, timeout=2)
        time.sleep(2)  # Wait for Arduino to reset
        
        print("✅ Serial connection established!")
        print("\n" + "-"*60)
        print("Reading Arduino startup messages...")
        print("-"*60)
        
        # Read startup messages
        time.sleep(1)
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"📨 Arduino says: {line}")
        
        print("\n" + "="*60)
        print("TESTING COMMANDS")
        print("="*60 + "\n")
        
        # Test 1: PING
        print("🧪 Test 1: PING Command")
        print("-" * 40)
        ser.write(b"PING\n")
        time.sleep(0.5)
        
        response = ""
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
                response += line
        
        if "PONG" in response:
            print("   ✅ PING test PASSED\n")
        else:
            print("   ❌ PING test FAILED - No PONG response\n")
        
        time.sleep(1)
        
        # Test 2: STATUS
        print("🧪 Test 2: STATUS Command")
        print("-" * 40)
        ser.write(b"STATUS\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        print()
        
        time.sleep(1)
        
        # Test 3: SUCCESS (LED test)
        print("🧪 Test 3: SUCCESS Command (Green LED should turn on for 2s)")
        print("-" * 40)
        print("   👀 Watch the Arduino - Green LED should light up!")
        ser.write(b"SUCCESS\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        
        print("   ⏱️  Waiting 2 seconds (Green LED should be ON)...")
        time.sleep(2)
        print("   ✅ SUCCESS test completed\n")
        
        time.sleep(1)
        
        # Test 4: FAIL (Red LED blink)
        print("🧪 Test 4: FAIL Command (Red LED should blink 3 times)")
        print("-" * 40)
        print("   👀 Watch the Arduino - Red LED should blink!")
        ser.write(b"FAIL\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        
        print("   ⏱️  Waiting 2 seconds (Red LED should blink 3x)...")
        time.sleep(2)
        print("   ✅ FAIL test completed\n")
        
        time.sleep(1)
        
        # Test 5: OPEN_GATE (Servo)
        print("🧪 Test 5: OPEN_GATE Command (Servo should move to 0°)")
        print("-" * 40)
        print("   👀 Watch the servo - should move to 0° (open position)!")
        ser.write(b"OPEN_GATE\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        
        print("   ⏱️  Gate should be open for 3 seconds...")
        time.sleep(3.5)
        
        # Check if gate auto-closed
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        
        print("   ✅ OPEN_GATE test completed (should auto-close after 3s)\n")
        
        time.sleep(1)
        
        # Test 6: CLOSE_GATE
        print("🧪 Test 6: CLOSE_GATE Command (Servo should move to 90°)")
        print("-" * 40)
        print("   👀 Watch the servo - should move to 90° (closed position)!")
        ser.write(b"CLOSE_GATE\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"   📨 {line}")
        
        print("   ✅ CLOSE_GATE test completed\n")
        
        # Final status check
        print("\n" + "="*60)
        print("FINAL STATUS CHECK")
        print("="*60 + "\n")
        
        ser.write(b"STATUS\n")
        time.sleep(0.5)
        
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"📊 {line}")
        
        # Close connection
        ser.close()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED!")
        print("="*60)
        
        print("\n📋 Summary:")
        print("   If you saw:")
        print("   ✅ PONG response → Arduino is receiving commands")
        print("   ✅ Green LED lit up → SUCCESS command works")
        print("   ✅ Red LED blinked → FAIL command works")
        print("   ✅ Servo moved → OPEN_GATE/CLOSE_GATE work")
        print("\n   If nothing happened:")
        print("   ❌ Check Arduino code is uploaded: arduino_rfid_servo.ino")
        print("   ❌ Check wiring: Servo on Pin 9, LEDs on Pin 11 & 12")
        print("   ❌ Check power: Servo needs 5V, RC522 needs 3.3V")
        
        return True
        
    except serial.SerialException as e:
        print(f"❌ Serial connection error: {e}")
        print("\nPossible issues:")
        print("  1. Arduino Serial Monitor is open (close it!)")
        print("  2. Another program is using the port")
        print("  3. Wrong COM port selected")
        print("  4. USB cable issue")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🔧 Arduino Direct Communication Tester")
    print("   This will test if your Arduino responds to commands\n")
    
    input("⚠️  IMPORTANT: Close Arduino Serial Monitor if open! Press Enter to continue...")
    
    success = test_arduino_communication()
    
    if success:
        print("\n✅ Communication test successful!")
        print("\nNext steps:")
        print("  1. If hardware didn't respond, check wiring")
        print("  2. If all worked, try running arduino_serial_bridge.py")
        print("  3. If bridge works but system doesn't, check backend integration")
    else:
        print("\n❌ Communication test failed!")
        print("\nTroubleshooting:")
        print("  1. Re-upload arduino_rfid_servo.ino to Arduino")
        print("  2. Check USB cable connection")
        print("  3. Verify COM port in Device Manager (Windows)")
        print("  4. Install Arduino drivers if needed")
    
    print("\n" + "="*60)
    input("\nPress Enter to exit...")

