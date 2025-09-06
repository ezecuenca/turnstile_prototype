# 🚀 Laptop-to-Raspberry Pi Connection Setup Guide

## 📋 Prerequisites

Before starting, ensure you have:
- ✅ Python 3.8+ installed on your laptop
- ✅ All required packages installed (`pip install -r requirements.txt`)
- ✅ Both laptop and Raspberry Pi on the same WiFi network
- ✅ Raspberry Pi with camera module connected

## 🔧 Step 1: Configure Your Laptop Server

### 1.1 Start the Server
Navigate to the `backend` folder and run:

```bash
# Option 1: Use the Python script
python run_server.py

# Option 2: Use the Windows batch file (Windows only)
start_server.bat

# Option 3: Manual uvicorn command
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 1.2 Verify Server is Running
You should see output like:
```
============================================================
🚀 FACE RECOGNITION SERVER STARTUP
============================================================
📱 Local IP Address: 192.168.1.100
🌐 Server will be accessible at:
   • http://192.168.1.100:8000
   • http://localhost:8000
   • http://127.0.0.1:8000

📋 For Raspberry Pi connection:
   • Use IP: 192.168.1.100
   • Port: 8000
============================================================
✅ Port 8000 is available
🚀 Starting server...
```

### 1.3 Test Local Connection
Run the test script to verify everything works:
```bash
python test_connection.py
```

You should see all tests pass with ✅ marks.

## 🔍 Step 2: Find Your Laptop's IP Address

The server startup script will show your IP address. Common formats:
- `192.168.1.XXX` (most common)
- `10.0.0.XXX`
- `172.16.XXX.XXX`

**Write down this IP address - you'll need it for the Raspberry Pi!**

## 🔧 Step 3: Configure Windows Firewall (if needed)

If the Raspberry Pi can't connect, you may need to allow the connection through Windows Firewall:

1. Open Windows Defender Firewall
2. Click "Allow an app or feature through Windows Defender Firewall"
3. Click "Change settings" and "Allow another app"
4. Browse to your Python executable or add port 8000
5. Make sure both Private and Public are checked

## 📱 Step 4: Raspberry Pi Setup (Next Phase)

Once your laptop server is running, you'll need to:

1. **Install required packages on Raspberry Pi:**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-opencv
   pip3 install requests pillow
   ```

2. **Create a connection script on the Pi** (we'll do this next)

3. **Test the connection from Pi to laptop**

## 🧪 Testing the Connection

### From Laptop (Local Test)
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test connection endpoint  
curl http://localhost:8000/connection_test
```

### From Raspberry Pi (Remote Test)
```bash
# Replace YOUR_LAPTOP_IP with your actual IP address
curl http://YOUR_LAPTOP_IP:8000/health
curl http://YOUR_LAPTOP_IP:8000/connection_test
```

## 🔧 Troubleshooting

### ❌ "Connection refused" errors
- Make sure server is running with `--host 0.0.0.0`
- Check Windows Firewall settings
- Verify both devices are on same network

### ❌ "Port already in use" errors
- Stop any existing server processes
- Change port in `run_server.py` if needed
- Check for other applications using port 8000

### ❌ Raspberry Pi can't reach laptop
- Double-check IP address
- Ensure both devices on same WiFi
- Try disabling Windows Firewall temporarily for testing
- Check router settings

## 📞 Next Steps

Once your laptop server is running and accessible, proceed to the Raspberry Pi setup phase where we'll:
1. Create the Pi client script
2. Set up camera integration
3. Test the full face recognition pipeline

---

**Current Status:** ✅ Laptop server configured and ready
**Next Phase:** Raspberry Pi client setup
