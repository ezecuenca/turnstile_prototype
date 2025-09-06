#!/usr/bin/env python3
"""
Test script to verify server connectivity and endpoints
Run this after starting your server to test the connection
"""

import requests
import json
import time

def test_server_connection(base_url="http://localhost:8000"):
    """Test the server connection and endpoints"""
    
    print("=" * 50)
    print("🔍 TESTING SERVER CONNECTION")
    print("=" * 50)
    
    # Test 1: Health check
    print("1️⃣ Testing health check endpoint...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check successful!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed with status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
    
    print()
    
    # Test 2: Connection test
    print("2️⃣ Testing connection test endpoint...")
    try:
        response = requests.get(f"{base_url}/connection_test", timeout=5)
        if response.status_code == 200:
            print("✅ Connection test successful!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Connection test failed with status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection test failed: {e}")
    
    print()
    
    # Test 3: Ping test with image
    print("3️⃣ Testing ping test endpoint...")
    try:
        # Create a simple test image (1x1 pixel)
        test_image_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\x0cIDATx\x9cc```\x00\x00\x00\x04\x00\x01\xf5\xd7\xd4\xc2\x00\x00\x00\x00IEND\xaeB`\x82'
        
        files = {'image': ('test.png', test_image_data, 'image/png')}
        response = requests.post(f"{base_url}/ping_test", files=files, timeout=10)
        
        if response.status_code == 200:
            print("✅ Ping test successful!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Ping test failed with status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Ping test failed: {e}")
    
    print()
    print("=" * 50)
    print("🎯 CONNECTION TEST COMPLETE")
    print("=" * 50)

def get_network_info():
    """Get network information for the server"""
    import socket
    
    try:
        # Get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        print("📱 NETWORK INFORMATION:")
        print(f"   Local IP: {local_ip}")
        print(f"   Server URL: http://{local_ip}:8000")
        print(f"   Local URL: http://localhost:8000")
        print()
        
    except Exception as e:
        print(f"❌ Could not determine network info: {e}")

if __name__ == "__main__":
    get_network_info()
    test_server_connection()
    
    print("\n💡 NEXT STEPS:")
    print("1. Make sure your server is running with: python run_server.py")
    print("2. Note your laptop's IP address from above")
    print("3. On your Raspberry Pi, you'll use this IP to connect")
    print("4. Test from Pi using: curl http://YOUR_LAPTOP_IP:8000/health")