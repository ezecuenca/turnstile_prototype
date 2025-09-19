#!/usr/bin/env python3
"""
Test RFID WebSocket integration
"""

import asyncio
import websockets
import json
import requests

async def test_rfid_websocket():
    """Test RFID WebSocket connection and card detection"""
    
    print("🧪 Testing RFID WebSocket Integration")
    print("=" * 50)
    
    # 1. Start RFID scanner
    print("1. Starting RFID scanner...")
    response = requests.post('http://localhost:8000/rfid/start')
    if response.ok:
        result = response.json()
        print(f"   ✅ {result['message']}")
    else:
        print(f"   ❌ Failed to start RFID scanner: {response.text}")
        return
    
    # 2. Connect to WebSocket
    print("2. Connecting to WebSocket...")
    try:
        uri = "ws://localhost:8000/ws"
        async with websockets.connect(uri) as websocket:
            print("   ✅ WebSocket connected")
            
            # 3. Wait for RFID detection
            print("3. Waiting for RFID card detection...")
            print("   📱 Place a card on the RFID reader now!")
            
            try:
                # Wait for RFID_DETECTED message
                message = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                print(f"   📨 Received message: {message}")
                
                if message.startswith("RFID_DETECTED:"):
                    card_uid = message.split(":")[1]
                    print(f"   🆔 Card detected: {card_uid}")
                    
                    # 4. Test user lookup
                    print("4. Testing user lookup...")
                    user_response = requests.get(f'http://localhost:8000/users/by-rfid/{card_uid}')
                    if user_response.ok:
                        user_data = user_response.json()
                        if user_data['success']:
                            print(f"   ✅ User found: {user_data['user']['full_name']}")
                        else:
                            print(f"   ❌ User not found: {user_data.get('error', 'Unknown error')}")
                    else:
                        print(f"   ❌ User lookup failed: {user_response.text}")
                else:
                    print(f"   ❌ Unexpected message: {message}")
                    
            except asyncio.TimeoutError:
                print("   ⏰ Timeout waiting for RFID detection")
                print("   💡 Make sure a card is placed on the reader")
            
    except Exception as e:
        print(f"   ❌ WebSocket connection failed: {e}")
    
    # 5. Stop RFID scanner
    print("5. Stopping RFID scanner...")
    response = requests.post('http://localhost:8000/rfid/stop')
    if response.ok:
        result = response.json()
        print(f"   ✅ {result['message']}")
    else:
        print(f"   ❌ Failed to stop RFID scanner: {response.text}")
    
    print("=" * 50)
    print("🏁 Test completed")

if __name__ == "__main__":
    asyncio.run(test_rfid_websocket())
