#!/usr/bin/env python3
"""
Basic connection test script for Raspberry Pi
Tests connectivity to the laptop server
"""

import requests
import socket
import time
import sys
from config import SERVER_URL, SERVER_IP, REQUEST_TIMEOUT

def test_network_connectivity():
    """Test basic network connectivity to the server"""
    print("=" * 50)
    print("🌐 TESTING NETWORK CONNECTIVITY")
    print("=" * 50)
    
    # Test 1: Ping test
    print("1️⃣ Testing ping to server...")
    try:
        # Create a socket connection to test basic connectivity
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((SERVER_IP, 8000))
        sock.close()
        
        if result == 0:
            print("✅ Ping successful - server is reachable")
        else:
            print("❌ Ping failed - server not reachable")
            return False
    except Exception as e:
        print(f"❌ Ping test failed: {e}")
        return False
    
    return True

def test_health_endpoint():
    """Test the health check endpoint"""
    print("\n2️⃣ Testing health endpoint...")
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            print("✅ Health check successful!")
            print(f"   Server Status: {data.get('status')}")
            print(f"   Message: {data.get('message')}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_connection_endpoint():
    """Test the connection test endpoint"""
    print("\n3️⃣ Testing connection endpoint...")
    try:
        response = requests.get(f"{SERVER_URL}/connection_test", timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            print("✅ Connection test successful!")
            print(f"   Status: {data.get('status')}")
            print(f"   Message: {data.get('message')}")
            return True
        else:
            print(f"❌ Connection test failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection test failed: {e}")
        return False

def test_ping_endpoint():
    """Test the ping endpoint with a dummy image"""
    print("\n4️⃣ Testing ping endpoint...")
    try:
        # Create a simple test image (1x1 pixel JPEG)
        test_image_data = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9'
        
        files = {'image': ('test.jpg', test_image_data, 'image/jpeg')}
        response = requests.post(f"{SERVER_URL}/ping_test", files=files, timeout=REQUEST_TIMEOUT)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Ping test successful!")
            print(f"   Status: {data.get('status')}")
            print(f"   Message: {data.get('message')}")
            return True
        else:
            print(f"❌ Ping test failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Ping test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 RASPBERRY PI CONNECTION TEST")
    print(f"📱 Testing connection to: {SERVER_URL}")
    print("=" * 50)
    
    # Run all tests
    tests = [
        test_network_connectivity,
        test_health_endpoint,
        test_connection_endpoint,
        test_ping_endpoint
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test in tests:
        if test():
            passed_tests += 1
        time.sleep(1)  # Brief pause between tests
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 TEST SUMMARY")
    print("=" * 50)
    print(f"✅ Passed: {passed_tests}/{total_tests}")
    print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("\n🎉 ALL TESTS PASSED!")
        print("✅ Raspberry Pi is ready to connect to the laptop server")
        return True
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("❌ Please check your network connection and server status")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
