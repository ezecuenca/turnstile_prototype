#!/usr/bin/env python3
"""
Configuration file for Raspberry Pi Face Recognition Client
"""

# Server Configuration
SERVER_IP = "192.168.0.106"  # Your laptop's IP address
SERVER_PORT = 8000
SERVER_URL = f"http://{SERVER_IP}:{SERVER_PORT}"

# Camera Configuration
CAMERA_RESOLUTION = (640, 480)
CAMERA_FPS = 30
IMAGE_QUALITY = 85  # JPEG quality (1-100)

# Network Configuration
REQUEST_TIMEOUT = 10  # seconds
MAX_RETRIES = 3

# Face Recognition Settings
FACE_DETECTION_CONFIDENCE = 0.5
RECOGNITION_DISTANCE_THRESHOLD = 1.2

# File Paths
TEMP_IMAGE_PATH = "/tmp/captured_image.jpg"
LOG_FILE_PATH = "/tmp/face_recognition_client.log"

# Test Configuration
TEST_MODE = True  # Set to False for production
DEBUG_MODE = True  # Enable debug logging
