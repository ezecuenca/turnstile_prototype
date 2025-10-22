"""
Test RFID card detection for user registration
This script simulates what happens when you click "Assign RFID Card" in the registration modal
"""

import asyncio
import websockets
import json

async def test_rfid_registration():
    """Test RFID WebSocket connection for registration"""
    print("=" * 60)
    print("TESTING RFID CARD DETECTION FOR REGISTRATION")
    print("=" * 60)
    
    try:
        # Connect to WebSocket
        print("\n1. Connecting to WebSocket...")
        uri = "ws://localhost:8000/ws"
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to WebSocket successfully!")
            
            print("\n2. Listening for RFID cards...")
            print("   Please tap your RFID card on the reader now...")
            print("   (Press Ctrl+C to stop)")
            
            # Listen for messages
            while True:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                    print(f"\n📨 Received message: {message}")
                    
                    if message.startswith('RFID_DETECTED:'):
                        card_uid = message.split(':')[1]
                        print(f"\n✅ RFID CARD DETECTED!")
                        print(f"   Card UID: {card_uid}")
                        
                        # Check if card is already assigned
                        print(f"\n3. Checking if card is already assigned...")
                        import requests
                        response = requests.get(f"http://localhost:8000/users/by-rfid/{card_uid}")
                        data = response.json()
                        
                        if data.get('success') and data.get('user'):
                            user = data['user']
                            print(f"   ⚠️  CARD IS ALREADY ASSIGNED")
                            print(f"   Owner: {user['full_name']}")
                            print(f"   ID: {user['id_no']}")
                            print(f"   Department: {user['department']}")
                        else:
                            print(f"   ✅ CARD IS AVAILABLE FOR NEW USER")
                            print(f"   This card can be assigned during registration")
                        
                        # Keep listening for more cards
                        print(f"\n   Tap another card to test, or press Ctrl+C to stop")
                    
                    elif message == 'ping':
                        await websocket.send('pong')
                        print("   💓 Heartbeat: ping/pong")
                    
                except asyncio.TimeoutError:
                    print("\n⏱️  No card detected in the last 30 seconds")
                    print("   Still listening... Tap a card or press Ctrl+C to stop")
                
    except websockets.exceptions.WebSocketException as e:
        print(f"\n❌ WebSocket Error: {e}")
        print("\nPossible issues:")
        print("  1. Backend server is not running")
        print("  2. Backend is not running on localhost:8000")
        print("  3. WebSocket endpoint is not available")
        
    except ConnectionRefusedError:
        print(f"\n❌ Connection Refused!")
        print("\nPlease ensure:")
        print("  1. Backend server is running (python backend/main.py)")
        print("  2. Server is running on http://localhost:8000")
        
    except KeyboardInterrupt:
        print("\n\n✋ Test stopped by user")
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n🔍 RFID Registration Test")
    print("This simulates the registration modal's 'Assign RFID Card' button\n")
    asyncio.run(test_rfid_registration())

