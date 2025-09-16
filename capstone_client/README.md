# 🍓 Raspberry Pi Face Recognition Client

This folder contains all the necessary files for the Raspberry Pi to connect to your laptop server and perform face recognition.

## 📁 **Files Included:**

- **`config.py`** - Configuration settings (server IP, camera settings, etc.)
- **`test_connection.py`** - Basic connectivity test to laptop server
- **`camera_client.py`** - Camera capture and image sending functionality
- **`face_recognition_client.py`** - Complete face recognition workflow
- **`requirements.txt`** - Python packages needed on Raspberry Pi
- **`README.md`** - This setup guide

## 🚀 **Quick Setup (5 minutes)**

### **Step 1: Copy files to Raspberry Pi**
1. Copy this entire `capstone_client` folder to your Raspberry Pi
2. Place it in your home directory or any convenient location

### **Step 2: Install dependencies**
```bash
cd capstone_client
pip3 install -r requirements.txt
```

### **Step 3: Update server IP (if needed)**
Edit `config.py` and change the `SERVER_IP` to match your laptop's IP address:
```python
SERVER_IP = "192.168.0.106"  # Change this to your laptop's IP
```

### **Step 4: Test connection**
```bash
python3 test_connection.py
```

## 📋 **Prerequisites**

### **Hardware:**
- ✅ Raspberry Pi 3B+ (or compatible)
- ✅ Camera module connected
- ✅ WiFi connection (same network as laptop)

### **Software:**
- ✅ Raspberry Pi OS (Bullseye or newer)
- ✅ Python 3.7+
- ✅ Camera enabled in raspi-config

## 🔧 **Setup Commands**

### **Enable Camera (if not done):**
```bash
sudo raspi-config
# Navigate to: Interface Options → Camera → Enable
sudo reboot
```

### **Install System Packages:**
```bash
sudo apt update
sudo apt install python3-pip python3-opencv python3-picamera2
```

### **Install Python Packages:**
```bash
cd capstone_client
pip3 install -r requirements.txt
```

## 🧪 **Testing Process**

### **1. Basic Connection Test**
```bash
python3 test_connection.py
```
**Expected Result:** All tests should pass with ✅ marks

### **2. Camera Test**
```bash
python3 camera_client.py
```
**Expected Result:** Camera should capture and send test image

### **3. Face Recognition Test**
```bash
python3 face_recognition_client.py
```
**Expected Result:** Complete face recognition workflow

## 📱 **Usage Instructions**

### **Test Connection:**
```bash
python3 test_connection.py
```

### **Test Camera:**
```bash
python3 camera_client.py
```

### **Run Face Recognition:**
```bash
python3 face_recognition_client.py
```

## 🎯 **Face Recognition Workflow**

1. **ID Selection** - Choose from test IDs or enter custom ID
2. **Face Capture** - Position face in front of camera
3. **Verification** - Send image and ID to laptop server
4. **Result** - Receive verification result (SUCCESS/FAIL)

### **Test IDs Available:**
- `2021-0001` - Anne Hathaway
- `2021-0002` - Patricia
- `2021-9999` - Unknown person

## ⚙️ **Configuration**

Edit `config.py` to customize settings:

```python
# Server settings
SERVER_IP = "192.168.0.106"  # Your laptop's IP
SERVER_PORT = 8000

# Camera settings
CAMERA_RESOLUTION = (640, 480)
CAMERA_FPS = 30
IMAGE_QUALITY = 85

# Network settings
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
```

## 🔧 **Troubleshooting**

### **Connection Issues:**
- Verify both devices on same WiFi network
- Check laptop server is running
- Confirm IP address in config.py

### **Camera Issues:**
- Ensure camera is enabled in raspi-config
- Check camera module is connected
- Try different camera index (0, 1, 2)

### **Package Issues:**
- Update system: `sudo apt update && sudo apt upgrade`
- Install missing packages: `pip3 install package_name`

## 📊 **Performance Notes**

### **Pi 3B+ Performance:**
- **Image Capture:** ~100ms
- **Network Upload:** ~1-2 seconds
- **Total Response:** ~2-3 seconds
- **Memory Usage:** ~50-100MB

### **Optimization Tips:**
- Use lower resolution for faster processing
- Reduce image quality for smaller file sizes
- Close unnecessary applications

## 🆘 **Support**

### **Common Issues:**
1. **"No module named 'cv2'"** → Install OpenCV: `pip3 install opencv-python`
2. **"Camera not found"** → Enable camera in raspi-config
3. **"Connection refused"** → Check server IP and network

### **Debug Mode:**
Set `DEBUG_MODE = True` in `config.py` for detailed logging.

## 🎉 **Success Indicators**

✅ **All connection tests pass**
✅ **Camera captures images**
✅ **Images sent to server successfully**
✅ **Face recognition returns results**
✅ **Verification workflow completes**

---

**Your Raspberry Pi is now ready to perform face recognition with your laptop server!** 🚀
