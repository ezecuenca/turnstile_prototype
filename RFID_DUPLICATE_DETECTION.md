# RFID Duplicate Detection System

## Overview
The system prevents duplicate RFID card assignments to ensure each card is unique to one user.

## How It Works

### 1. **Real-Time Detection During Registration**
When you click "Assign RFID Card" and tap a card:

- ✅ The system **immediately checks** if the card is already assigned
- ✅ If assigned, shows: `⚠️ This RFID card is already assigned to [Name] (ID: [ID Number]). Please use a different card.`
- ✅ If available, the card UID is assigned to the form

**Code Location:** `frontend/src/components/AnalyticsDashboard.js` (lines 140-152)
```javascript
// Check if this RFID is already assigned to another user
const response = await fetch(`http://localhost:8000/users/by-rfid/${uid}`);
const data = await response.json();

if (data.success && data.user) {
  // RFID card is already assigned!
  setRegisterError(`⚠️ This RFID card is already assigned to ${data.user.full_name}...`);
  return;
}
```

### 2. **Backend Validation on Registration Submit**
When you click "Register" to submit the form:

- ✅ The backend **validates** the RFID UID before creating the user
- ✅ Checks database for existing RFID assignments
- ✅ Returns error if duplicate is found

**Code Location:** `backend/main.py` (lines 1865-1866)
```python
if db.query(models.User).filter(models.User.rfid_uid == rfid_uid).first():
    return {"success": False, "error": "RFID UID already assigned"}
```

### 3. **User-Friendly Error Messages**
The frontend displays specific, helpful error messages:

- **During Card Scan:** Shows who the card is assigned to
- **On Submit:** Shows clear warning with alternative action
- **Duplicate ID:** Alerts if ID number is already registered

**Code Location:** `frontend/src/components/AnalyticsDashboard.js` (lines 222-232)

## User Flow

### Scenario 1: New RFID Card (Available)
1. Click "Assign RFID Card"
2. Tap card on reader
3. ✅ Card UID appears in form
4. Continue with registration

### Scenario 2: Duplicate RFID Card (Already Assigned)
1. Click "Assign RFID Card"
2. Tap card on reader
3. ⚠️ Error shows: "This RFID card is already assigned to Patricia Wannie Perez (ID: 12345678901)"
4. User must use a different card
5. Click "Assign RFID Card" again to scan a new card

## Database Schema
The `users` table has a **unique constraint** on the `rfid_uid` column to prevent database-level duplicates:

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255),
    id_no VARCHAR(20) UNIQUE,
    rfid_uid VARCHAR(50) UNIQUE,  -- Ensures no duplicates
    ...
);
```

## API Endpoints Used

### Check RFID Assignment
**GET** `/users/by-rfid/{rfid_uid}`
- Returns user data if RFID is assigned
- Returns error if RFID is not found
- Used for real-time duplicate checking

### Register User
**POST** `/register_user`
- Validates all fields including RFID
- Checks for duplicate ID and RFID
- Returns specific error messages

## Benefits

1. ✅ **Prevents Duplicate Cards** → Each card is unique to one user
2. ✅ **Immediate Feedback** → User knows right away if card is taken
3. ✅ **Shows Owner Info** → Helps identify if wrong card was used
4. ✅ **Database Protection** → Backend validation ensures data integrity
5. ✅ **Better UX** → Clear error messages guide user to solution

## Testing

### Test Duplicate Detection
1. Register a user with RFID card (e.g., "123ABC")
2. Try to register another user with the same card
3. Expected: Error message showing the card is already assigned

### Test Available Card
1. Use a new RFID card that's never been registered
2. Expected: Card UID appears in form, no error

## Summary
The system uses **two layers of protection**:
- **Frontend check** (immediate feedback during card scan)
- **Backend validation** (final check before database insert)

This ensures RFID cards remain unique and users get helpful feedback when issues occur! 🎯

