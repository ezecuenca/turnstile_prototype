#!/usr/bin/env python3
"""
Camera client for Raspberry Pi
Captures images and sends them to the laptop server
"""

import cv2
import requests
import time
import os
import sys
from PIL import Image
import io
from config import (
    SERVER_URL, CAMERA_RESOLUTION, CAMERA_FPS, 
    IMAGE_QUALITY, REQUEST_TIMEOUT, MAX_RETRIES,
    TEMP_IMAGE_PATH, DEBUG_MODE
)

class CameraClient:
    def __init__(self):
        """Initialize the camera client"""
        self.camera = None
        self.server_url = SERVER_URL
        
    def initialize_camera(self):
        """Initialize the camera"""
        try:
            # Try different camera initialization methods
            camera_methods = [
                self._try_picamera2,
                self._try_opencv_camera,
                self._try_opencv_camera_index_1,
                self._try_opencv_camera_index_2
            ]
            
            for method in camera_methods:
                if method():
                    return True
            
            print("❌ All camera initialization methods failed")
            return False
            
        except Exception as e:
            print(f"❌ Camera initialization failed: {e}")
            return False
    
    def _try_picamera2(self):
        """Try to initialize PiCamera2"""
        try:
            from picamera2 import Picamera2
            self.camera = Picamera2()
            config = self.camera.create_preview_configuration(
                main={"size": CAMERA_RESOLUTION},
                buffer_count=4
            )
            self.camera.configure(config)
            self.camera.start()
            print("✅ PiCamera2 initialized successfully")
            return True
        except ImportError:
            print("⚠️  PiCamera2 not available")
            return False
        except Exception as e:
            print(f"⚠️  PiCamera2 failed: {e}")
            return False
    
    def _try_opencv_camera(self):
        """Try to initialize OpenCV camera with index 0"""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                return False
                
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_RESOLUTION[0])
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_RESOLUTION[1])
            self.camera.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
            
            # Test if we can actually read a frame
            ret, frame = self.camera.read()
            if not ret:
                self.camera.release()
                return False
            
            print("✅ OpenCV camera (index 0) initialized successfully")
            return True
            
        except Exception as e:
            print(f"⚠️  OpenCV camera (index 0) failed: {e}")
            return False
    
    def _try_opencv_camera_index_1(self):
        """Try to initialize OpenCV camera with index 1"""
        try:
            self.camera = cv2.VideoCapture(1)
            if not self.camera.isOpened():
                return False
                
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_RESOLUTION[0])
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_RESOLUTION[1])
            self.camera.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
            
            # Test if we can actually read a frame
            ret, frame = self.camera.read()
            if not ret:
                self.camera.release()
                return False
            
            print("✅ OpenCV camera (index 1) initialized successfully")
            return True
            
        except Exception as e:
            print(f"⚠️  OpenCV camera (index 1) failed: {e}")
            return False
    
    def _try_opencv_camera_index_2(self):
        """Try to initialize OpenCV camera with index 2"""
        try:
            self.camera = cv2.VideoCapture(2)
            if not self.camera.isOpened():
                return False
                
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_RESOLUTION[0])
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_RESOLUTION[1])
            self.camera.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
            
            # Test if we can actually read a frame
            ret, frame = self.camera.read()
            if not ret:
                self.camera.release()
                return False
            
            print("✅ OpenCV camera (index 2) initialized successfully")
            return True
            
        except Exception as e:
            print(f"⚠️  OpenCV camera (index 2) failed: {e}")
            return False
    
    def capture_image(self, show_preview=False):
        """Capture an image from the camera"""
        try:
            if hasattr(self.camera, 'capture_array'):
                # PiCamera2
                frame = self.camera.capture_array()
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                if show_preview:
                    # Show preview for PiCamera2
                    preview_frame = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
                    cv2.imshow('Face Recognition - Press SPACE to capture, Q to quit', preview_frame)
                    cv2.waitKey(1)
                
                return frame_rgb
            else:
                # OpenCV
                ret, frame = self.camera.read()
                if not ret:
                    print("❌ Failed to capture image")
                    return None
                
                if show_preview:
                    # Show live preview
                    cv2.imshow('Face Recognition - Press SPACE to capture, Q to quit', frame)
                    cv2.waitKey(1)
                
                return frame
                
        except Exception as e:
            print(f"❌ Image capture failed: {e}")
            return None
    
    def live_preview_capture(self, auto_capture=False):
        """Show live preview and capture when ready"""
        if auto_capture:
            print("📸 Starting automatic face detection...")
            print("Position your face in the camera. Auto-capture when face detected.")
            print("Press Q to quit")
        else:
            print("📸 Starting live preview...")
            print("Press SPACE to capture, Q to quit")
        
        if not self.initialize_camera():
            return None
        
        # Load face detection cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        try:
            face_detected_frames = 0
            required_frames = 10  # Stable detection for 10 frames
            
            while True:
                image = self.capture_image()
                if image is None:
                    continue
                
                # Convert to grayscale for face detection
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                
                # Detect faces
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                # Draw rectangles around faces
                display_image = image.copy()
                face_detected = len(faces) > 0
                
                for (x, y, w, h) in faces:
                    if face_detected:
                        # Green box for detected face
                        cv2.rectangle(display_image, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(display_image, "Face Detected", (x, y-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Add status text
                if auto_capture:
                    if face_detected:
                        face_detected_frames += 1
                        status = f"Face Detected - Auto-capture in {max(0, required_frames - face_detected_frames)}"
                        color = (0, 255, 0)
                    else:
                        face_detected_frames = 0
                        status = "Position your face in the camera"
                        color = (0, 0, 255)
                    
                    cv2.putText(display_image, status, (10, 30), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                else:
                    status = "Press SPACE to capture"
                    cv2.putText(display_image, status, (10, 30), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Show the frame
                cv2.imshow('Face Recognition - Auto Detection', display_image)
                
                # Check for automatic capture
                if auto_capture and face_detected_frames >= required_frames:
                    print("✅ Face detected! Auto-capturing...")
                    cv2.destroyAllWindows()
                    return image
                
                # Check for manual controls
                key = cv2.waitKey(1) & 0xFF
                if key == ord(' ') and not auto_capture:  # Spacebar to capture
                    print("✅ Image captured!")
                    cv2.destroyAllWindows()
                    return image
                elif key == ord('q'):  # Q to quit
                    print("❌ Capture cancelled")
                    cv2.destroyAllWindows()
                    return None
                    
        except KeyboardInterrupt:
            print("\n🛑 Preview stopped")
            cv2.destroyAllWindows()
            return None
        finally:
            self.cleanup()
    
    def save_image(self, image, filename=TEMP_IMAGE_PATH):
        """Save image to file"""
        try:
            cv2.imwrite(filename, image)
            return filename
        except Exception as e:
            print(f"❌ Failed to save image: {e}")
            return None
    
    def send_image_to_server(self, image, endpoint="/ping_test"):
        """Send image to the server"""
        try:
            # Convert image to JPEG bytes
            success, buffer = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, IMAGE_QUALITY])
            if not success:
                print("❌ Failed to encode image")
                return None
            
            image_bytes = buffer.tobytes()
            
            # Prepare the request
            files = {'image': ('captured_image.jpg', image_bytes, 'image/jpeg')}
            
            # Send request with retry logic
            for attempt in range(MAX_RETRIES):
                try:
                    if DEBUG_MODE:
                        print(f"📤 Sending image to server (attempt {attempt + 1}/{MAX_RETRIES})...")
                    
                    response = requests.post(
                        f"{self.server_url}{endpoint}",
                        files=files,
                        timeout=REQUEST_TIMEOUT
                    )
                    
                    if response.status_code == 200:
                        if DEBUG_MODE:
                            print("✅ Image sent successfully!")
                        return response.json()
                    else:
                        print(f"❌ Server returned status {response.status_code}")
                        
                except requests.exceptions.RequestException as e:
                    print(f"❌ Request failed (attempt {attempt + 1}): {e}")
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(2)  # Wait before retry
                    continue
            
            print("❌ All retry attempts failed")
            return None
            
        except Exception as e:
            print(f"❌ Failed to send image: {e}")
            return None
    
    def test_camera_capture(self):
        """Test camera capture functionality"""
        print("📸 Testing camera capture...")
        
        if not self.initialize_camera():
            return False
        
        # Capture test image
        image = self.capture_image()
        if image is None:
            return False
        
        print(f"✅ Image captured successfully ({image.shape[1]}x{image.shape[0]})")
        
        # Save test image
        filename = self.save_image(image)
        if filename:
            print(f"✅ Image saved to: {filename}")
        
        # Send test image to server
        print("📤 Sending test image to server...")
        result = self.send_image_to_server(image)
        
        if result:
            print("✅ Test image sent successfully!")
            print(f"   Server response: {result}")
            return True
        else:
            print("❌ Failed to send test image")
            return False
    
    def continuous_capture(self, duration=10):
        """Capture images continuously for a specified duration"""
        print(f"📸 Starting continuous capture for {duration} seconds...")
        
        if not self.initialize_camera():
            return False
        
        start_time = time.time()
        capture_count = 0
        
        try:
            while time.time() - start_time < duration:
                image = self.capture_image()
                if image is not None:
                    capture_count += 1
                    if DEBUG_MODE:
                        print(f"📸 Captured image {capture_count}")
                
                time.sleep(1)  # Capture every second
                
        except KeyboardInterrupt:
            print("\n🛑 Continuous capture stopped by user")
        
        print(f"✅ Continuous capture completed: {capture_count} images captured")
        return True
    
    def cleanup(self):
        """Clean up camera resources"""
        try:
            if hasattr(self.camera, 'close'):
                self.camera.close()
            elif hasattr(self.camera, 'release'):
                self.camera.release()
            print("✅ Camera resources cleaned up")
        except Exception as e:
            print(f"⚠️  Cleanup warning: {e}")

def main():
    """Main function for testing"""
    print("📸 RASPBERRY PI CAMERA CLIENT")
    print("=" * 50)
    
    client = CameraClient()
    
    try:
        # Test camera functionality
        if client.test_camera_capture():
            print("\n🎉 Camera test successful!")
            
            # Ask user if they want continuous capture
            response = input("\nDo you want to test continuous capture? (y/n): ")
            if response.lower() == 'y':
                client.continuous_capture(5)  # 5 seconds
        else:
            print("\n❌ Camera test failed")
            return False
            
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
    finally:
        client.cleanup()
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
