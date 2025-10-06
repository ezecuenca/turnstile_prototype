# Multiple Attendance Cycles Support

## Overview

The attendance system now supports **multiple TIME IN/TIME OUT cycles per day** for the same person. This allows users to:
- Clock in and out multiple times in a single day
- Track lunch breaks, mid-day departures, etc.
- Start a new cycle after completing a previous one

---

## How It Works

### Previous Behavior ❌
- **1st Scan**: TIME IN
- **2nd Scan**: TIME OUT
- **3rd Scan**: ALREADY COMPLETED (blocked)
- **Result**: Only ONE cycle per day allowed

### New Behavior ✅
- **1st Scan**: TIME IN (Cycle 1)
- **2nd Scan**: TIME OUT (Cycle 1 complete)
- **3rd Scan**: TIME IN (Cycle 2 starts)
- **4th Scan**: TIME OUT (Cycle 2 complete)
- **5th Scan**: TIME IN (Cycle 3 starts)
- **Result**: Unlimited cycles per day

---

## Implementation Details

### Key Change: Most Recent Record Check

The system now queries for the **most recent** attendance log instead of just any log:

```python
# OLD QUERY ❌
existing_log = db.query(AttendanceLog).filter(
    user_id == user.id,
    log_date == today
).first()  # Returns first record (oldest)

# NEW QUERY ✅
existing_log = db.query(AttendanceLog).filter(
    user_id == user.id,
    log_date == today
).order_by(AttendanceLog.time_in.desc()).first()  # Returns most recent record
```

### Cycle Logic

```python
if existing_log:
    if existing_log.time_out is None:
        # Most recent cycle is OPEN → Complete it with TIME OUT
        existing_log.time_out = current_time
        status_message = "TIME OUT"
    else:
        # Most recent cycle is CLOSED → Start NEW cycle with TIME IN
        new_log = AttendanceLog(user_id=user.id, time_in=current_time, log_date=today)
        status_message = "TIME IN"
else:
    # No record exists → Create first TIME IN
    new_log = AttendanceLog(user_id=user.id, time_in=current_time, log_date=today)
    status_message = "TIME IN"
```

---

## Database Schema

The `attendance_logs` table supports multiple records per user per day:

```sql
CREATE TABLE attendance_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    time_in DATETIME NOT NULL,
    time_out DATETIME NULL,
    log_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

**Example Records**:
```
| id | user_id | time_in          | time_out         | log_date   |
|----|---------|------------------|------------------|------------|
| 1  | 123     | 2025-10-06 08:00 | 2025-10-06 12:00 | 2025-10-06 | <- Cycle 1
| 2  | 123     | 2025-10-06 13:00 | 2025-10-06 17:00 | 2025-10-06 | <- Cycle 2
| 3  | 123     | 2025-10-06 18:00 | NULL             | 2025-10-06 | <- Cycle 3 (open)
```

---

## Use Cases

### Scenario 1: Morning & Afternoon Shift
1. **08:00 AM** - Scan → TIME IN (arrives)
2. **12:00 PM** - Scan → TIME OUT (lunch break)
3. **01:00 PM** - Scan → TIME IN (returns from lunch)
4. **05:00 PM** - Scan → TIME OUT (goes home)

**Result**: 2 complete attendance cycles

### Scenario 2: Multiple Short Sessions
1. **09:00 AM** - Scan → TIME IN (arrives)
2. **10:30 AM** - Scan → TIME OUT (emergency leave)
3. **11:00 AM** - Scan → TIME IN (returns)
4. **12:00 PM** - Scan → TIME OUT (lunch)
5. **01:00 PM** - Scan → TIME IN (returns)
6. **05:00 PM** - Scan → TIME OUT (goes home)

**Result**: 3 complete attendance cycles

### Scenario 3: Forgot to Time Out
1. **08:00 AM** - Scan → TIME IN (arrives)
2. *(Forgets to scan when leaving at 12:00 PM)*
3. **01:00 PM** - Scan → TIME OUT (accidentally completes morning cycle)
4. **01:01 PM** - Scan → TIME IN (starts new cycle)
5. **05:00 PM** - Scan → TIME OUT (goes home)

**Result**: 2 cycles (first has incorrect TIME OUT, but system allows correction)

---

## Analytics Impact

### Stats Counting

The system counts **total attendance records**, not unique users:

```python
# Query for today's attendance
total_entries_today = db.query(AttendanceLog).filter(log_date == today).count()
```

**Example**:
- Patricia: 2 cycles (4 records: 2 TIME IN + 2 TIME OUT) → Counts as **2**
- Nino: 1 cycle (2 records: 1 TIME IN + 1 TIME OUT) → Counts as **1**
- **Total**: 3 attendance records

### Export Reports

PDF exports show **all attendance records**, not just the latest:

```
Patricia Wannie Perez
- TIME IN:  08:00 AM | TIME OUT: 12:00 PM
- TIME IN:  01:00 PM | TIME OUT: 05:00 PM

Nino Lucido
- TIME IN:  09:00 AM | TIME OUT: 06:00 PM
```

---

## Files Modified

✅ `backend/main.py` - Updated attendance logic in **4 locations**:
1. `/verify_rfid` endpoint (line ~1010)
2. `/verify_face_first` endpoint (line ~1263)
3. `/verify` endpoint (line ~1435)
4. WebSocket live recognition (line ~1584)

**Changes**:
- Added `.order_by(AttendanceLog.time_in.desc())` to get most recent record
- Changed "ALREADY COMPLETED" logic to create new TIME IN instead

---

## Testing Checklist

- [ ] First scan → TIME IN (creates first cycle)
- [ ] Second scan → TIME OUT (completes first cycle)
- [ ] Third scan → TIME IN (starts second cycle)
- [ ] Fourth scan → TIME OUT (completes second cycle)
- [ ] Fifth scan → TIME IN (starts third cycle)
- [ ] Analytics count increases with each new cycle
- [ ] PDF export shows all cycles for each user
- [ ] Database has multiple records per user per day

---

## Important Notes

1. **No Daily Limit**: Users can create unlimited cycles per day
2. **Automatic Cycle Creation**: No need to manually reset or clear previous cycles
3. **Database Growth**: More cycles = more database records (monitor storage)
4. **Analytics Accuracy**: Stats now reflect total attendance records, not unique users

---

## Migration from Previous System

If you have existing data with "ALREADY COMPLETED" status:
1. No migration needed - old data remains valid
2. New scans will automatically create new cycles
3. Old blocked users can now scan again

---

## Future Enhancements (Optional)

Consider adding:
- **Daily cycle limit** (e.g., max 5 cycles per day)
- **Minimum cycle duration** (e.g., cycle must be at least 30 minutes)
- **Automatic TIME OUT** (auto-close open cycles at end of day)
- **Cycle analytics** (average cycles per user, most active times, etc.)

