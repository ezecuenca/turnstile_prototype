#!/usr/bin/env python3
"""
Face Recognition Client for Raspberry Pi
Complete face recognition workflow with ID scanning simulation
"""

import cv2
import requests
import time
import sys
import json
from camera_client import CameraClient
from config import (
    SERVER_URL, REQUEST_TIMEOUT, MAX_RETRIES, 
    DEBUG_MODE, FACE_DETECTION_CONFIDENCE
)

class FaceRecognitionClient:
    def __init__(self):
        """Initialize the face recognition client"""
        self.camera_client = CameraClient()
        self.server_url = SERVER_URL
        
    def fetch_available_ids(self):
        """Fetch available user IDs from the database"""
        try:
            print("📋 Fetching user IDs from database...")
            response = requests.get(f"{self.server_url}/get_users", timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                users = response.json()
                if users:
                    print("✅ User IDs fetched successfully!")
                    return users
                else:
                    print("⚠️  No users found in database")
                    return []
            else:
                print(f"❌ Failed to fetch users: Status {response.status_code}")
                return []
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching users: {e}")
            return []
    
    def simulate_id_scan(self):
        """Simulate ID card scanning with dynamic database IDs"""
        print("🆔 Simulating ID card scan...")
        
        # Fetch real user IDs from database
        users = self.fetch_available_ids()
        
        if not users:
            print("⚠️  No users available from database, using fallback IDs")
            # Fallback to static IDs if database fetch fails
            test_ids = ["202400123", "2024-00789", "2021-9999"]
            user_display = [
                {"id_no": "202400123", "full_name": "Patricia Wannie", "role": "student"},
                {"id_no": "2024-00789", "full_name": "Anne Hathaway", "role": "staff"},
                {"id_no": "2021-9999", "full_name": "Unknown Person", "role": "unknown"}
            ]
        else:
            # Use real database users
            test_ids = [user["id_no"] for user in users]
            user_display = users
        
        print("Available user IDs:")
        for i, user in enumerate(user_display, 1):
            role_display = user.get("role", "unknown")
            name_display = user.get("full_name", "Unknown")
            id_display = user.get("id_no", test_ids[i-1] if i-1 < len(test_ids) else "unknown")
            print(f"   {i}. {id_display} - {name_display} ({role_display})")
        
        try:
            choice = input(f"\nSelect ID number (1-{len(user_display)}) or enter custom ID: ").strip()
            
            if choice.isdigit() and 1 <= int(choice) <= len(user_display):
                selected_user = user_display[int(choice) - 1]
                selected_id = selected_user["id_no"]
                print(f"✅ Selected: {selected_id} - {selected_user.get('full_name', 'Unknown')}")
            else:
                selected_id = choice if choice else (test_ids[0] if test_ids else "202400123")
                print(f"✅ Custom ID entered: {selected_id}")
                
            return selected_id
            
        except KeyboardInterrupt:
            print("\n🛑 ID selection cancelled")
            return None
    
    def capture_face_image(self):
        """Capture a face image from the camera with live preview"""
        print("📸 Face capture options:")
        print("1. Live preview (manual - press SPACE)")
        print("2. Auto-capture (automatic when face detected)")
        print("3. Quick capture (no preview)")
        
        try:
            choice = input("Select mode (1-3): ").strip()
            
            if choice == "1":
                print("📸 Starting live preview...")
                print("You will see a live camera window.")
                print("Position your face in the camera view and press SPACE to capture.")
                
                # Use live preview capture (manual)
                image = self.camera_client.live_preview_capture(auto_capture=False)
                
            elif choice == "2":
                print("📸 Starting automatic face detection...")
                print("You will see a live camera window with green boxes around detected faces.")
                print("Auto-capture when face is stable for 1 second.")
                
                # Use live preview capture (automatic)
                image = self.camera_client.live_preview_capture(auto_capture=True)
                
            else:
                print("📸 Quick capture mode...")
                print("Position your face in front of the camera...")
                
                if not self.camera_client.initialize_camera():
                    print("❌ Failed to initialize camera")
                    return None
                
                # Countdown for positioning
                for i in range(3, 0, -1):
                    print(f"   Capturing in {i}...")
                    time.sleep(1)
                
                # Quick capture without preview
                image = self.camera_client.capture_image()
                self.camera_client.cleanup()
            
            if image is None:
                print("❌ Failed to capture image or capture cancelled")
                return None
            
            print("✅ Face image captured successfully!")
            return image
            
        except KeyboardInterrupt:
            print("\n🛑 Image capture cancelled")
            return None
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return None
    
    def verify_face_with_id(self, id_no, face_image):
        """Send face image and ID to server for verification"""
        print(f"🔍 Verifying face with ID: {id_no}")
        
        try:
            # Save image locally for debugging
            debug_path = "/tmp/debug_face_image.jpg"
            cv2.imwrite(debug_path, face_image)
            print(f"🔍 Debug: Image saved to {debug_path}")
            print(f"🔍 Debug: Image shape: {face_image.shape}")
            
            # Convert image to JPEG bytes
            success, buffer = cv2.imencode('.jpg', face_image, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if not success:
                print("❌ Failed to encode image")
                return None
            
            image_bytes = buffer.tobytes()
            print(f"🔍 Debug: Image size: {len(image_bytes)} bytes")
            
            # Prepare the request
            files = {'image': ('face_image.jpg', image_bytes, 'image/jpeg')}
            data = {'id_no': id_no}
            
            # Send request with retry logic
            for attempt in range(MAX_RETRIES):
                try:
                    print(f"📤 Sending verification request (attempt {attempt + 1}/{MAX_RETRIES})...")
                    print(f"📤 Sending to: {self.server_url}/verify")
                    
                    response = requests.post(
                        f"{self.server_url}/verify",
                        files=files,
                        data=data,
                        timeout=REQUEST_TIMEOUT
                    )
                    
                    print(f"📤 Server response status: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"📤 Server response: {result}")
                        return result
                    else:
                        print(f"❌ Server returned status {response.status_code}")
                        print(f"❌ Response text: {response.text}")
                        
                except requests.exceptions.RequestException as e:
                    print(f"❌ Request failed (attempt {attempt + 1}): {e}")
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(2)  # Wait before retry
                    continue
            
            print("❌ All retry attempts failed")
            return None
            
        except Exception as e:
            print(f"❌ Verification failed: {e}")
            return None
    
    def process_verification_result(self, result):
        """Process and display verification result"""
        if not result:
            print("❌ No verification result received")
            return False
        
        status = result.get('status', 'UNKNOWN')
        
        print("\n" + "=" * 60)
        print("🎯 VERIFICATION RESULT")
        print("=" * 60)
        
        if status == "SUCCESS":
            user_info = result.get('user', {})
            attendance_info = result.get('attendance', {})
            
            print("✅ VERIFICATION SUCCESSFUL!")
            print("   ✅ ID and face match")
            print("   ✅ Access granted")
            print()
            print("👤 USER INFORMATION:")
            print(f"   Name: {user_info.get('full_name', 'Unknown')}")
            print(f"   ID: {user_info.get('id_no', 'Unknown')}")
            print(f"   Role: {user_info.get('role', 'Unknown')}")
            print(f"   Department: {user_info.get('department', 'Unknown')}")
            print()
            print("📊 ATTENDANCE UPDATE:")
            print(f"   Action: {attendance_info.get('action', 'Unknown')}")
            print(f"   Time: {attendance_info.get('time', 'Unknown')}")
            print(f"   Date: {attendance_info.get('date', 'Unknown')}")
            
            # Show attendance status clearly
            action = attendance_info.get('action', '')
            if action == "TIME IN":
                print("\n🟢 STATUS: CHECKED IN")
            elif action == "TIME OUT":
                print("\n🔴 STATUS: CHECKED OUT")
            
            return True
            
        elif status == "FAIL_ID_NOT_FOUND":
            print("❌ VERIFICATION FAILED")
            print("   ❌ ID not found in database")
            print("   ❌ Access denied")
            
        elif status == "FAIL_NO_FACE":
            print("❌ VERIFICATION FAILED")
            print("   ❌ No face detected in image")
            print("   ❌ Access denied")
            
        elif status == "MISMATCH":
            print("❌ VERIFICATION FAILED")
            print("   ❌ ID and face do not match")
            print("   ❌ Access denied")
            
        else:
            print(f"❌ UNKNOWN STATUS: {status}")
            print("   ❌ Access denied")
        
        return False
    
    def run_verification_workflow(self):
        """Run the complete face recognition workflow"""
        print("🚀 FACE RECOGNITION WORKFLOW")
        print("=" * 50)
        
        # Step 1: Simulate ID scan
        id_no = self.simulate_id_scan()
        if not id_no:
            return False
        
        # Step 2: Capture face image
        face_image = self.capture_face_image()
        if face_image is None:
            return False
        
        # Step 3: Verify face with ID
        result = self.verify_face_with_id(id_no, face_image)
        
        # Step 4: Process result
        success = self.process_verification_result(result)
        
        return success
    
    def run_continuous_mode(self):
        """Run in continuous verification mode"""
        print("🔄 CONTINUOUS VERIFICATION MODE")
        print("Press Ctrl+C to stop")
        print("=" * 50)
        
        verification_count = 0
        success_count = 0
        
        try:
            while True:
                print(f"\n--- Verification #{verification_count + 1} ---")
                
                success = self.run_verification_workflow()
                verification_count += 1
                
                if success:
                    success_count += 1
                
                print(f"\n📊 Progress: {success_count}/{verification_count} successful")
                
                # Ask if user wants to continue
                try:
                    response = input("\nContinue verification? (y/n): ").strip().lower()
                    if response != 'y':
                        break
                except KeyboardInterrupt:
                    break
                    
        except KeyboardInterrupt:
            print("\n🛑 Continuous mode stopped by user")
        
        # Final summary
        print("\n" + "=" * 50)
        print("📊 FINAL SUMMARY")
        print("=" * 50)
        print(f"Total verifications: {verification_count}")
        print(f"Successful: {success_count}")
        print(f"Failed: {verification_count - success_count}")
        print(f"Success rate: {(success_count/verification_count*100):.1f}%" if verification_count > 0 else "N/A")

def main():
    """Main function"""
    print("🎭 RASPBERRY PI FACE RECOGNITION CLIENT")
    print("=" * 50)
    
    client = FaceRecognitionClient()
    
    try:
        # Ask user for mode
        print("Select mode:")
        print("1. Single verification")
        print("2. Continuous verification")
        
        choice = input("Enter choice (1-2): ").strip()
        
        if choice == "1":
            # Single verification
            success = client.run_verification_workflow()
            if success:
                print("\n🎉 Verification completed successfully!")
            else:
                print("\n❌ Verification failed")
                
        elif choice == "2":
            # Continuous mode
            client.run_continuous_mode()
            
        else:
            print("❌ Invalid choice")
            return False
            
    except KeyboardInterrupt:
        print("\n🛑 Program stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
