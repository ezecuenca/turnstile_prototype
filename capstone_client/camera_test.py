#!/usr/bin/env python3
"""
Simple camera test script for Raspberry Pi
Helps diagnose camera issues
"""

import cv2
import sys
import time

def test_camera_detection():
    """Test if camera is detected by the system"""
    print("🔍 Testing camera detection...")
    
    try:
        # Check if camera is enabled
        import subprocess
        result = subprocess.run(['vcgencmd', 'get_camera'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Camera status: {result.stdout.strip()}")
            if 'detected=1' in result.stdout:
                print("✅ Camera detected by system")
                return True
            else:
                print("❌ Camera not detected by system")
                return False
        else:
            print("⚠️  Could not check camera status")
            return False
    except Exception as e:
        print(f"⚠️  Error checking camera: {e}")
        return False

def test_opencv_camera(index):
    """Test OpenCV camera with specific index"""
    print(f"📸 Testing OpenCV camera index {index}...")
    
    try:
        cap = cv2.VideoCapture(index)
        if not cap.isOpened():
            print(f"❌ Could not open camera index {index}")
            return False
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret:
            print(f"❌ Could not read frame from camera index {index}")
            cap.release()
            return False
        
        print(f"✅ Camera index {index} working - Frame size: {frame.shape}")
        cap.release()
        return True
        
    except Exception as e:
        print(f"❌ Error testing camera index {index}: {e}")
        return False

def test_picamera2():
    """Test PiCamera2 if available"""
    print("📸 Testing PiCamera2...")
    
    try:
        from picamera2 import Picamera2
        camera = Picamera2()
        
        # Try to configure camera
        config = camera.create_preview_configuration(
            main={"size": (640, 480)},
            buffer_count=4
        )
        camera.configure(config)
        camera.start()
        
        # Try to capture a frame
        frame = camera.capture_array()
        print(f"✅ PiCamera2 working - Frame size: {frame.shape}")
        
        camera.close()
        return True
        
    except ImportError:
        print("⚠️  PiCamera2 not available")
        return False
    except Exception as e:
        print(f"❌ PiCamera2 error: {e}")
        return False

def main():
    """Main test function"""
    print("📸 RASPBERRY PI CAMERA DIAGNOSTIC")
    print("=" * 50)
    
    # Test 1: System camera detection
    system_ok = test_camera_detection()
    
    # Test 2: PiCamera2
    picamera2_ok = test_picamera2()
    
    # Test 3: OpenCV cameras
    opencv_results = []
    for index in [0, 1, 2]:
        opencv_results.append(test_opencv_camera(index))
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 CAMERA TEST SUMMARY")
    print("=" * 50)
    print(f"System detection: {'✅' if system_ok else '❌'}")
    print(f"PiCamera2: {'✅' if picamera2_ok else '❌'}")
    print(f"OpenCV index 0: {'✅' if opencv_results[0] else '❌'}")
    print(f"OpenCV index 1: {'✅' if opencv_results[1] else '❌'}")
    print(f"OpenCV index 2: {'✅' if opencv_results[2] else '❌'}")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    if not system_ok:
        print("1. Enable camera in raspi-config:")
        print("   sudo raspi-config")
        print("   Navigate to: Interface Options → Camera → Enable")
        print("   Then reboot: sudo reboot")
    
    if not any([picamera2_ok] + opencv_results):
        print("2. Install camera packages:")
        print("   sudo apt install python3-picamera2 python3-opencv")
    
    if not picamera2_ok and any(opencv_results):
        print("3. Camera working with OpenCV - this is fine!")
    
    if any([picamera2_ok] + opencv_results):
        print("✅ Camera is working! You can proceed with the main scripts.")
    else:
        print("❌ No camera method working. Check hardware and software setup.")

if __name__ == "__main__":
    main()

