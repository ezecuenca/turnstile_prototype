# Test Red LED Blink 🔴

## 🧪 Manual Test

To verify if the FAIL command works on Arduino:

### **Step 1: Stop the Bridge**
```bash
Ctrl + C
```

### **Step 2: Open Serial Monitor**
- Arduino IDE → Tools → Serial Monitor
- Set baud: 115200

### **Step 3: Send FAIL Command**

Type in Serial Monitor:
```
FAIL
```

**Expected Result:**
- Should see: `ACK:FAIL_FEEDBACK`
- Red LED should **blink 3 times**
- Red LED stays ON at the end

---

## 🔍 If Red LED Doesn't Blink:

### **Check 1: Is Red LED wired to Pin 4?**
- Red LED positive leg → Pin 4
- Through 220Ω resistor → GND

### **Check 2: Test with manual blink:**

In Serial Monitor, type:
```
OPEN_GATE
```
Then:
```
CLOSE_GATE
```

Does Red LED turn ON/OFF? If NO → wiring issue!

---

## 🐛 Possible Issues:

1. **Red LED on wrong pin** (should be Pin 4 now, not Pin 11)
2. **LED polarity reversed** (flip the LED around)
3. **No resistor or wrong resistor** (should be 220Ω)
4. **Arduino code not uploaded** (upload latest version)

---

## ✅ Quick Fix:

If nothing works, let's add a test function!

Tell me what happens when you type `FAIL` in Serial Monitor!

