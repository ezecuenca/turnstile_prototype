"""
Manual FAIL command test via WebSocket
Sends FAIL command directly to Arduino through backend
"""

import asyncio
import websockets

async def send_fail():
    print("\n🔧 Manual FAIL Command Test\n")
    print("This will send FAIL command to Arduino via WebSocket")
    print("Make sure backend and bridge are running!\n")
    
    try:
        # Connect to backend WebSocket
        async with websockets.connect("ws://localhost:8000/ws") as websocket:
            print("✅ Connected to backend WebSocket")
            
            # Send FAIL command
            print("\n📤 Sending FAIL command...")
            await websocket.send("FAIL")
            print("✅ FAIL command sent!")
            
            print("\n👀 Watch your Arduino:")
            print("   • Red LED should blink 3 times")
            print("   • Bridge terminal should show:")
            print("     📥 WebSocket message: FAIL")
            print("     📤 Sent to Arduino: FAIL")
            print("\n⏱️  Waiting 3 seconds...")
            await asyncio.sleep(3)
            
            print("\n✅ Test complete!")
            print("\nDid the Red LED blink? (If no, Arduino isn't receiving command)")
            
    except ConnectionRefusedError:
        print("❌ Cannot connect to backend!")
        print("   Make sure backend is running: python run_server.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(send_fail())

