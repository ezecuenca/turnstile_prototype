#!/usr/bin/env python3
"""
Simple RFID test without WebSocket dependency
"""

import requests
import time

def test_rfid_integration():
    """Test RFID scanner and user lookup"""
    
    print("🧪 Testing RFID Integration")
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
    
    # 2. Test direct detection
    print("2. Testing direct card detection...")
    print("   📱 Place a card on the RFID reader now!")
    
    for i in range(10):  # Try 10 times
        response = requests.get('http://localhost:8000/rfid/detect')
        if response.ok:
            result = response.json()
            if result['card_detected']:
                card_uid = result['card_uid']
                print(f"   🆔 Card detected: {card_uid}")
                
                # 3. Test user lookup
                print("3. Testing user lookup...")
                user_response = requests.get(f'http://localhost:8000/users/by-rfid/{card_uid}')
                if user_response.ok:
                    user_data = user_response.json()
                    if user_data['success']:
                        print(f"   ✅ User found: {user_data['user']['full_name']}")
                        print(f"   📧 ID: {user_data['user']['id_no']}")
                        print(f"   🏢 Department: {user_data['user']['department']}")
                        print("   🎉 RFID integration is working!")
                        break
                    else:
                        print(f"   ❌ User not found: {user_data.get('error', 'Unknown error')}")
                else:
                    print(f"   ❌ User lookup failed: {user_response.text}")
                break
            else:
                print(f"   ⏳ No card detected (attempt {i+1}/10)")
                time.sleep(1)
        else:
            print(f"   ❌ Detection request failed: {response.text}")
    
    # 4. Stop RFID scanner
    print("4. Stopping RFID scanner...")
    response = requests.post('http://localhost:8000/rfid/stop')
    if response.ok:
        result = response.json()
        print(f"   ✅ {result['message']}")
    else:
        print(f"   ❌ Failed to stop RFID scanner: {response.text}")
    
    print("=" * 50)
    print("🏁 Test completed")

if __name__ == "__main__":
    test_rfid_integration()