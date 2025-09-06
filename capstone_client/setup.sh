#!/bin/bash
# Raspberry Pi Setup Script for Face Recognition Client

echo "🍓 Raspberry Pi Face Recognition Client Setup"
echo "=============================================="

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo; then
    echo "⚠️  Warning: This script is designed for Raspberry Pi"
    read -p "Continue anyway? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Update system
echo "📦 Updating system packages..."
sudo apt update
sudo apt upgrade -y

# Install system dependencies
echo "📦 Installing system dependencies..."
sudo apt install -y python3-pip python3-opencv python3-picamera2 git

# Install Python packages
echo "📦 Installing Python packages..."
pip3 install -r requirements.txt

# Check camera
echo "📸 Checking camera..."
if vcgencmd get_camera | grep -q "detected=1"; then
    echo "✅ Camera detected and enabled"
else
    echo "⚠️  Camera not detected or not enabled"
    echo "   Run: sudo raspi-config"
    echo "   Navigate to: Interface Options → Camera → Enable"
fi

# Test Python imports
echo "🐍 Testing Python imports..."
python3 -c "import cv2; import requests; import PIL; print('✅ All packages imported successfully')" 2>/dev/null || {
    echo "❌ Some packages failed to import"
    echo "   Try: pip3 install --upgrade -r requirements.txt"
}

echo ""
echo "🎉 Setup completed!"
echo ""
echo "Next steps:"
echo "1. Edit config.py to set your laptop's IP address"
echo "2. Run: python3 test_connection.py"
echo "3. Run: python3 camera_client.py"
echo "4. Run: python3 face_recognition_client.py"
echo ""
echo "For help, see README.md"
