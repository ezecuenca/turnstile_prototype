"""
Simple Arduino Check - No interaction needed
Just shows if Arduino is responding
"""

import serial
import serial.tools.list_ports
import time

print("\n" + "="*60)
print("Simple Arduino Communication Check")
print("="*60 + "\n")

# Find ports
print("🔍 Available COM ports:")
ports = serial.tools.list_ports.comports()

if not ports:
    print("❌ No COM ports found!")
    print("\nIs Arduino plugged in?")
    exit()

arduino_port = None
for port in ports:
    print(f"   • {port.device} - {port.description}")
    if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
        arduino_port = port.device
        print(f"     ✅ This looks like Arduino!")

if not arduino_port:
    print("\n⚠️ No Arduino auto-detected")
    print("Try the most recent COM port")
    arduino_port = ports[0].device

print(f"\n📡 Testing connection to: {arduino_port}")
print("-" * 60)

try:
    # Connect
    ser = serial.Serial(arduino_port, 115200, timeout=2)
    print("✅ Serial port opened successfully")
    
    # Wait for Arduino to boot
    print("⏱️  Waiting 2 seconds for Arduino to initialize...")
    time.sleep(2)
    
    # Read any startup messages
    print("\n📨 Arduino startup messages:")
    time.sleep(0.5)
    startup_msgs = []
    while ser.in_waiting:
        msg = ser.readline().decode('utf-8', errors='ignore').strip()
        if msg:
            print(f"   {msg}")
            startup_msgs.append(msg)
    
    if not startup_msgs:
        print("   ⚠️ No startup messages (Arduino might not have code uploaded)")
    
    # Send PING
    print("\n🏓 Sending PING command...")
    ser.write(b"PING\n")
    time.sleep(1)
    
    ping_response = False
    while ser.in_waiting:
        msg = ser.readline().decode('utf-8', errors='ignore').strip()
        if msg:
            print(f"   📨 {msg}")
            if "PONG" in msg:
                ping_response = True
    
    if ping_response:
        print("   ✅ Arduino responded to PING!")
    else:
        print("   ❌ No PONG response - Arduino code might not be running")
    
    # Send SUCCESS (visual test)
    print("\n🟢 Sending SUCCESS command...")
    print("   👀 Watch your Arduino - Green LED should light up!")
    ser.write(b"SUCCESS\n")
    time.sleep(0.5)
    
    while ser.in_waiting:
        msg = ser.readline().decode('utf-8', errors='ignore').strip()
        if msg:
            print(f"   📨 {msg}")
    
    time.sleep(2)
    
    # Send OPEN_GATE (servo test)
    print("\n📐 Sending OPEN_GATE command...")
    print("   👀 Watch your Arduino - Servo should move!")
    ser.write(b"OPEN_GATE\n")
    time.sleep(0.5)
    
    while ser.in_waiting:
        msg = ser.readline().decode('utf-8', errors='ignore').strip()
        if msg:
            print(f"   📨 {msg}")
    
    time.sleep(1)
    
    ser.close()
    
    print("\n" + "="*60)
    print("Test Complete!")
    print("="*60)
    
    print("\n📋 Summary:")
    if ping_response:
        print("   ✅ Arduino is responding to commands")
        print("\n   If hardware didn't move:")
        print("      • Check servo wiring (Pin 9)")
        print("      • Check LED wiring (Pins 11 & 12)")
        print("      • Check power supply (5V for servo)")
    else:
        print("   ❌ Arduino is NOT responding")
        print("\n   Next steps:")
        print("      1. Upload arduino_rfid_servo.ino using Arduino IDE")
        print("      2. Select correct board (Arduino Uno)")
        print("      3. Select correct COM port")
        print("      4. Click Upload button")
        print("      5. Run this test again")
    
except serial.SerialException as e:
    print(f"❌ Cannot open serial port: {e}")
    print("\nPossible issues:")
    print("   • Arduino Serial Monitor is open (close it!)")
    print("   • Another program is using the port")
    print("   • Wrong COM port")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n")

