# RFID Registration Troubleshooting Guide

## Issue: RFID Card Not Detected During User Registration

### Symptoms
- You click "Assign RFID Card" in the registration modal
- Button shows "Listening for card..."
- You tap your RFID card on the reader
- **Nothing happens** - card UID doesn't appear

---

## ✅ Step-by-Step Troubleshooting

### 1. **Check if Backend is Running**
```bash
# In terminal, make sure backend is running
cd backend
python main.py
```

**Expected output:**
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**If not running:** Start the backend server first!

---

### 2. **Check if RFID Scanner Service is Active**

The RFID scanner needs to be running to detect cards. There are TWO ways to start it:

#### Option A: Use the "Start RFID Scanner" button
- Click the **"Start RFID Scanner"** button in the dashboard
- This will start the RFID service AND open the camera

#### Option B: The registration modal now auto-starts it
- When you click "Assign RFID Card", it should automatically start the RFID scanner
- Check browser console for: `✅ RFID scanner started for registration`

---

### 3. **Check Browser Console for Errors**

Open browser developer tools (F12) and look for these messages:

#### ✅ **Good Messages:**
```javascript
🔄 Starting RFID scanner for registration...
✅ RFID scanner started for registration
🔗 Registration RFID WebSocket connected
✅ Ready to scan - Please tap your RFID card now...
```

#### ❌ **Error Messages:**
```javascript
❌ Registration RFID WebSocket error
Cannot connect to backend for RFID
```

**If you see errors:**
- Backend is not running on `localhost:8000`
- WebSocket connection failed
- Firewall blocking WebSocket connections

---

### 4. **Test RFID Detection Manually**

Run the test script to verify RFID is working:

```bash
cd backend
python test_rfid_registration.py
```

**Expected output:**
```
TESTING RFID CARD DETECTION FOR REGISTRATION
============================================================
1. Connecting to WebSocket...
✅ Connected to WebSocket successfully!

2. Listening for RFID cards...
   Please tap your RFID card on the reader now...

📨 Received message: RFID_DETECTED:ABC123DEF456

✅ RFID CARD DETECTED!
   Card UID: ABC123DEF456

3. Checking if card is already assigned...
   ✅ CARD IS AVAILABLE FOR NEW USER
```

**If this doesn't work:**
- Arduino is not connected
- `arduino_serial_bridge.py` is not running
- RFID reader hardware issue

---

### 5. **Check Arduino Serial Bridge**

The Arduino bridge must be running to relay RFID data:

```bash
cd backend
python arduino_serial_bridge.py
```

**Expected output:**
```
🔗 Connecting to Arduino on COM3...
✅ Arduino connected successfully!
✅ Listening for WebSocket connections on ws://localhost:8000/ws
```

**If you see errors:**
- Arduino is not connected to COM3
- COM port is wrong (check Device Manager)
- Arduino sketch is not uploaded

---

### 6. **Check WebSocket Connection**

#### In Browser Console:
When you click "Assign RFID Card", you should see:
```javascript
🔗 Registration RFID WebSocket connected
✅ Ready to scan - Please tap your RFID card now...
```

When you tap a card:
```javascript
📨 Registration WebSocket received: RFID_DETECTED:ABC123
🆔 RFID Card detected for registration: ABC123
✅ RFID card is available, assigning to registration form
```

---

## 🔧 Common Issues & Solutions

### Issue 1: WebSocket Not Connecting
**Symptoms:** Error message "Cannot connect to backend for RFID"

**Solutions:**
1. Ensure backend is running on `http://localhost:8000`
2. Check if WebSocket endpoint is accessible: Open `ws://localhost:8000/ws` in a WebSocket client
3. Check firewall settings - allow WebSocket connections

### Issue 2: RFID Scanner Not Running
**Symptoms:** Card tap does nothing, no console messages

**Solutions:**
1. Click "Start RFID Scanner" button first
2. Check if `arduino_serial_bridge.py` is running
3. Verify Arduino is connected and COM port is correct

### Issue 3: Multiple WebSocket Connections
**Symptoms:** RFID detected in main scanner but not in registration modal

**Solutions:**
1. The registration modal now creates its own WebSocket
2. Messages should be broadcast to ALL WebSocket clients
3. Check backend console for: `Sent RFID_DETECTED:ABC123 to WebSocket`

### Issue 4: Card Detected But Nothing Happens
**Symptoms:** Console shows "RFID_DETECTED" but form doesn't update

**Solutions:**
1. Check if the card is already assigned (different error should show)
2. Verify the WebSocket message format is correct
3. Check browser console for JavaScript errors

### Issue 5: Arduino Bridge Not Forwarding Data
**Symptoms:** Arduino detects card but WebSocket doesn't receive it

**Solutions:**
1. Restart `arduino_serial_bridge.py`
2. Check if Arduino Serial Monitor is open (close it - only one can read serial at a time)
3. Verify Arduino sketch is correct and uploaded

---

## 🧪 Testing Workflow

### Test 1: Basic RFID Detection
1. Start backend: `python backend/main.py`
2. Start bridge: `python backend/arduino_serial_bridge.py`
3. Run test: `python backend/test_rfid_registration.py`
4. Tap card → Should see card UID

### Test 2: Registration Modal
1. Open dashboard in browser
2. Click "Register New User"
3. Click "Assign RFID Card"
4. Check console for: `✅ Ready to scan - Please tap your RFID card now...`
5. Tap card → Card UID should appear in form

### Test 3: Duplicate Detection
1. Register a user with a card (e.g., card ABC123)
2. Try to register another user with the same card
3. Should see: `⚠️ This RFID card is already assigned to [Name]`

---

## 📋 Checklist

Before reporting an issue, verify:

- [ ] Backend server is running (`http://localhost:8000`)
- [ ] Arduino is connected and bridge is running
- [ ] Browser console shows WebSocket connection
- [ ] Test script can detect cards (`test_rfid_registration.py`)
- [ ] Arduino Serial Monitor is CLOSED
- [ ] No other program is using the COM port
- [ ] RFID reader has power and is working
- [ ] Card is within range of reader

---

## 🔍 Debug Mode

### Enhanced Logging Added
The registration modal now has extensive console logging:

**When you click "Assign RFID Card":**
```javascript
🔄 Starting RFID scanner for registration...
✅ RFID scanner started for registration
🔗 Registration RFID WebSocket connected
✅ Ready to scan - Please tap your RFID card now...
```

**When you tap a card:**
```javascript
📨 Registration WebSocket received: RFID_DETECTED:ABC123
🆔 RFID Card detected for registration: ABC123
[Checking if assigned...]
✅ RFID card is available, assigning to registration form
```

**If card is already assigned:**
```javascript
⚠️ RFID already assigned to: Patricia Wannie Perez
```

---

## 🚨 Emergency Reset

If nothing works, try this complete reset:

1. **Stop everything:**
   - Close browser
   - Stop backend (Ctrl+C)
   - Stop bridge (Ctrl+C)
   - Unplug Arduino, wait 5 seconds, plug back in

2. **Restart in order:**
   ```bash
   # Terminal 1: Start backend
   cd backend
   python main.py

   # Terminal 2: Start Arduino bridge
   cd backend
   python arduino_serial_bridge.py

   # Terminal 3 (optional): Test RFID
   cd backend
   python test_rfid_registration.py
   ```

3. **Open browser:**
   - Open dashboard
   - Open developer console (F12)
   - Try registration again

---

## 📞 Still Having Issues?

Check these logs for more details:

1. **Backend Console:** Should show RFID detections
2. **Browser Console:** Should show WebSocket messages
3. **Arduino Serial Monitor:** Should show card UIDs (but close it before testing)

The new enhanced logging should help identify exactly where the issue is occurring! 🎯

