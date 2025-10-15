"""
Test if Arduino responds while bridge is running
This connects to backend WebSocket and sends test commands
"""

import asyncio
import websockets

async def test_commands():
    """Send test commands through WebSocket"""
    
    print("\n" + "="*60)
    print("Testing Arduino Through Live Bridge")
    print("="*60 + "\n")
    
    print("⚠️  Make sure these are running:")
    print("   1. Backend server (python run_server.py)")
    print("   2. Arduino bridge (python arduino_serial_bridge.py)")
    print()
    
    input("Press Enter when ready...")
    
    try:
        # Connect to backend WebSocket
        print("\n🌐 Connecting to backend WebSocket...")
        async with websockets.connect("ws://localhost:8000/ws") as websocket:
            print("✅ Connected to backend!")
            
            # Wait for connection acknowledgment
            await asyncio.sleep(1)
            
            # Test commands
            commands = [
                ("SUCCESS", "Green LED should turn ON"),
                ("OPEN_GATE", "Servo should move to 0°"),
                ("FAIL", "Red LED should blink 3x"),
                ("CLOSE_GATE", "Servo should move to 90°"),
            ]
            
            for cmd, description in commands:
                print(f"\n🧪 Sending: {cmd}")
                print(f"   Expected: {description}")
                print(f"   👀 WATCH YOUR ARDUINO!")
                
                # Send command
                await websocket.send(cmd)
                print(f"   ✅ Command sent via WebSocket")
                
                # Wait to see the effect
                print(f"   ⏱️  Waiting 3 seconds...")
                await asyncio.sleep(3)
            
            print("\n" + "="*60)
            print("Test Complete!")
            print("="*60)
            
            print("\n📋 Results:")
            print("   Did you see:")
            print("   • Green LED light up? (SUCCESS)")
            print("   • Servo move to 0°? (OPEN_GATE)")
            print("   • Red LED blink 3x? (FAIL)")
            print("   • Servo move to 90°? (CLOSE_GATE)")
            print()
            print("   If YES → Arduino is working! ✅")
            print("   If NO → Check:")
            print("      1. Arduino code uploaded?")
            print("      2. Wiring correct?")
            print("      3. Power supply sufficient?")
            
    except ConnectionRefusedError:
        print("\n❌ Cannot connect to backend!")
        print("   Is backend server running? (python run_server.py)")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n🔧 Arduino Live Test via Bridge")
    print("   This sends commands through the bridge to Arduino\n")
    
    asyncio.run(test_commands())
    
    print("\n")

