#!/usr/bin/env python3
"""
Manual Face Recognition Test for Laptop Server
Tests face recognition with manual ID selection using your laptop's camera
"""

import cv2
import requests
import json
import time
from datetime import datetime
import numpy as np

# Configuration
SERVER_URL = "http://localhost:8000"
VERIFY_ENDPOINT = f"{SERVER_URL}/verify"
GET_USERS_ENDPOINT = f"{SERVER_URL}/get_users"

def get_available_users():
    """Fetch available users from the database"""
    try:
        response = requests.get(GET_USERS_ENDPOINT)
        if response.status_code == 200:
            users = response.json()
            print(f"✅ Found {len(users)} users in database:")
            for i, user in enumerate(users, 1):
                print(f"  {i}. {user['full_name']} (ID: {user['id_no']}) - {user['role']}")
            return users
        else:
            print(f"❌ Failed to fetch users: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        return []

def capture_image_from_camera():
    """Capture image from laptop camera with auto-capture"""
    print("📸 Opening camera for face capture...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Could not open camera")
        return None
    
    print("📹 Camera opened. Auto-capturing every 3 seconds...")
    print("   Press 'ESC' to cancel and return to menu")
    
    last_capture_time = 0
    capture_interval = 3  # Capture every 3 seconds
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to read from camera")
            break
        
        current_time = time.time()
        
        # Display countdown on frame
        time_since_last = current_time - last_capture_time
        remaining = max(0, capture_interval - time_since_last)
        
        cv2.putText(frame, f"Auto-capture in: {int(remaining) + 1}s", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Press ESC to cancel", 
                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Display the frame
        cv2.imshow('Face Recognition Test - Auto-capture', frame)
        
        # Auto-capture every 3 seconds
        if current_time - last_capture_time >= capture_interval:
            print("📸 Auto-capturing image...")
            # Save the captured frame
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_capture_{timestamp}.jpg"
            cv2.imwrite(filename, frame)
            print(f"✅ Image saved as: {filename}")
            last_capture_time = current_time
            
            # Return the captured image filename
            cap.release()
            cv2.destroyAllWindows()
            return filename
        
        # Check for ESC key to cancel
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC key
            print("❌ Capture cancelled")
            cap.release()
            cv2.destroyAllWindows()
            return None
    
    cap.release()
    cv2.destroyAllWindows()
    return None

def test_face_recognition(id_no, image_path):
    """Test face recognition with the server"""
    print(f"\n🔍 Testing face recognition...")
    print(f"   ID: {id_no}")
    print(f"   Image: {image_path}")
    
    try:
        # Prepare the request
        with open(image_path, 'rb') as image_file:
            files = {'image': (image_path, image_file, 'image/jpeg')}
            data = {'id_no': id_no}
            
            print("📤 Sending request to server...")
            response = requests.post(VERIFY_ENDPOINT, files=files, data=data)
            
        print(f"📥 Server response: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n" + "="*50)
            print("🎯 FACE RECOGNITION RESULT:")
            print("="*50)
            
            if result['status'] == 'SUCCESS':
                print("✅ SUCCESS - Face and ID match!")
                print(f"   👤 User: {result['user']['full_name']}")
                print(f"   🆔 ID: {result['user']['id_no']}")
                print(f"   👔 Role: {result['user']['role']}")
                print(f"   🏢 Department: {result['user']['department']}")
                print(f"   ⏰ {result['attendance']['action']} at {result['attendance']['time']}")
                print(f"   📅 Date: {result['attendance']['date']}")
                
            elif result['status'] == 'MISMATCH':
                print("❌ MISMATCH - ID and face do not match")
                
            elif result['status'] == 'FAIL_NO_FACE':
                print("❌ FAIL - No face detected in image")
                
            elif result['status'] == 'FAIL_ID_NOT_FOUND':
                print("❌ FAIL - Scanned ID not found in database")
                
            else:
                print(f"❓ Unknown status: {result['status']}")
                
            print("="*50)
            
        else:
            print(f"❌ Server error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error during recognition: {e}")

def main():
    print("🎯 MANUAL FACE RECOGNITION TEST")
    print("="*50)
    
    # Test server connection
    print("🔗 Testing server connection...")
    try:
        health_response = requests.get(f"{SERVER_URL}/health")
        if health_response.status_code == 200:
            print("✅ Server is running and accessible")
        else:
            print("❌ Server health check failed")
            return
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Make sure your server is running with: python run_server.py")
        return
    
    # Get available users
    users = get_available_users()
    if not users:
        print("❌ No users found. Please check your database.")
        return
    
    while True:
        print(f"\n{'='*50}")
        print("🎯 FACE RECOGNITION TEST MENU")
        print("="*50)
        
        # Display users
        print("Available users:")
        for i, user in enumerate(users, 1):
            print(f"  {i}. {user['full_name']} (ID: {user['id_no']}) - {user['role']}")
        
        print(f"  {len(users)+1}. Exit")
        
        # Get user selection
        try:
            choice = input(f"\nSelect user (1-{len(users)+1}): ").strip()
            
            if choice == str(len(users)+1):
                print("👋 Exiting test...")
                break
                
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(users):
                selected_user = users[choice_idx]
                print(f"\n✅ Selected: {selected_user['full_name']} (ID: {selected_user['id_no']})")
                
                # Capture image
                image_path = capture_image_from_camera()
                if image_path:
                    # Test recognition
                    test_face_recognition(selected_user['id_no'], image_path)
                else:
                    print("❌ No image captured")
            else:
                print("❌ Invalid selection")
                
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n👋 Exiting test...")
            break

if __name__ == "__main__":
    main()
