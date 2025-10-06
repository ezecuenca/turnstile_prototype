# Cycle-Based Face-First Verification System

## Overview
The verification system has been updated to use a **cycle-based approach** instead of continuous scanning. This ensures better control and user experience.

## How It Works

### Verification Cycle
```
1. Camera opens
2. Face recognition happens ONCE (automatically after 1 second)
3. System waits for ID card scan to confirm
4. Shows result (match/mismatch/error)
5. After 3 seconds, cycle automatically repeats for next person
```

### Step-by-Step Flow

#### Step 1: Start RFID Scanner
- User clicks "Start RFID Scanner"
- Camera opens in popup window
- Status shows: "📸 Recognizing face... Show your face to the camera"

#### Step 2: Automatic Face Recognition (Once)
- After 1 second, system captures face ONCE
- Status updates based on result:
  - ✅ Success: "Face recognized: [Name] - Now tap your ID card!"
  - ❌ No Face: "No face detected - Please show your face" (auto-retry after 3 sec)
  - ❌ Not Recognized: "Face not recognized - Please try again" (auto-retry after 3 sec)
  - ❌ Spoofing: "Photo/fake face detected - Use real face" (auto-retry after 3 sec)
- **IMPORTANT**: No recognition result is displayed yet - only camera status updates

#### Step 3: Wait for ID Card
- System waits for user to tap RFID card
- Status shows "waiting" indicator (yellow background)
- Face result is stored temporarily but NOT displayed
- No more face captures until ID is scanned

#### Step 4: ID Confirmation & Result Display
- User taps RFID card
- System checks if face matches ID:
  - **Match**: NOW shows SUCCESS result + logs attendance
  - **Mismatch**: NOW shows FAILED result with both names
- **This is when the recognition result appears on screen!**

#### Step 5: Auto-Reset Cycle
- After 1.5 seconds of showing result in camera preview
- System automatically resets:
  - Clears previous result
  - Updates status: "📸 Ready for next person - Show your face to the camera"
  - Triggers new face recognition for next person
- Next person can now be verified

## Key Features

### One Face Recognition Per Cycle
- Face is captured ONCE, not continuously
- Prevents multiple recognitions before ID scan
- More predictable and controlled

### Result Display Only After ID Scan
- **Face recognition result is NOT shown immediately**
- Result is stored temporarily in `window.faceRecognitionResult`
- **Recognition result only appears AFTER ID scan confirms match/mismatch**
- This prevents showing incomplete/premature results

### Visual Feedback
- Camera status updates in real-time
- Different colors for different states:
  - Blue: Processing/recognizing
  - Yellow: Waiting for ID scan
  - Status messages guide the user
- Main dashboard only shows result after full verification

### Automatic Cycling
- No manual reset needed
- System automatically prepares for next person
- Seamless multi-user workflow

### Error Handling
- Failed face recognition: System ready for retry
- Mismatch: Shows both names, then resets
- All errors automatically clear after 3 seconds

## Technical Implementation

### Key Functions

#### `startContinuousFaceRecognition(video)`
- Renamed but now captures ONCE, not continuously
- Waits 1 second for camera to stabilize
- Captures single frame and processes

#### `handleRFIDDetected(rfidData)`
- Receives RFID card tap
- Compares with face recognition result
- Triggers auto-reset after showing result

#### `updateCameraStatus(message, isWaiting)`
- Updates popup window status display
- Changes styling based on state
- Provides real-time feedback

#### `testFaceRecognition(imageBlob)`
- Processes face capture
- Updates camera status based on result
- Stores result in `window.faceRecognitionResult` (NOT in `testResult` state)
- Does NOT display recognition result - waits for RFID confirmation
- Auto-retries on failures (no face, not recognized, spoofing) after 3 seconds

### State Management
```javascript
- testResult: Final verification result (ONLY set after ID scan)
- rfidDetected: Current RFID card UID
- rfidUser: User data from RFID card
- window.faceRecognitionResult: Temporary storage for face result
```

**Important**: 
- Face recognition stores result in `window.faceRecognitionResult` (temporary)
- `testResult` is ONLY set after ID scan confirms match/mismatch
- All states are cleared after each cycle completion

## User Experience

### For Single User
1. Stand in front of camera
2. Face is recognized automatically (camera shows status, but NO result yet)
3. Tap ID card to confirm
4. **NOW see the final result** (SUCCESS or MISMATCH)
5. Done! (Camera preview resets for next person after 1.5 seconds)

### For Multiple Users (Queue)
1. Person 1: Face → ID → Result → Auto-reset (1.5 sec)
2. Person 2: Face → ID → Result → Auto-reset (1.5 sec)
3. Person 3: Face → ID → Result → Auto-reset (1.5 sec)
... and so on

### No Manual Steps
- ✅ No need to click "capture"
- ✅ No need to click "reset"
- ✅ No need to wait for continuous scanning
- ✅ System handles everything automatically
- ✅ Result only shows when verification is complete (after ID scan)

## Configuration

### Timing Constants
```javascript
- Face capture delay: 1000ms (1 second after camera opens)
- Camera preview result display: 1500ms (1.5 seconds before auto-reset)
```

These can be adjusted in `AnalyticsDashboard.js`:
- `setTimeout(..., 1000)` - Face capture delay (in startContinuousFaceRecognition)
- `setTimeout(..., 1500)` - Camera preview auto-reset time (in handleRFIDDetected)

## Troubleshooting

### Face Not Detected
- Camera status shows error immediately
- No need to wait - just position face properly
- New capture happens automatically when ready

### Wrong Person Recognized
- Mismatch will be caught when ID is scanned
- System shows both names
- Auto-resets after 3 seconds

### ID Card Not Working
- Face recognition result is stored
- Can try tapping card again
- Result won't be lost until timeout

## Benefits Over Continuous Mode

1. **No Duplicate Scans**: Face captured once, not repeatedly
2. **Better Control**: Clear start/end of each verification
3. **Lower Resource Usage**: Only processes when needed
4. **Clearer Workflow**: Users know exactly what to do
5. **Automatic Queue**: Handles multiple users smoothly
6. **No Manual Reset**: System prepares for next user automatically

## Future Enhancements

Possible improvements:
- Configurable timing via settings
- Sound notifications for each step
- Display queue position for multiple users
- Automatic camera close after inactivity
- Manual "Next" button option alongside auto-reset

