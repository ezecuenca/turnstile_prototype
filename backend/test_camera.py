# FILE: backend/test_camera.py

import cv2

# --- Try to open the default camera (index 0) ---
camera_index = 0
print(f"Attempting to open camera at index {camera_index}...")

cap = cv2.VideoCapture(camera_index)

# --- Check if the camera opened successfully ---
if not cap.isOpened():
    print(f"❌ ERROR: Cannot open camera at index {camera_index}.")
    print("Is the camera being used by another program (Zoom, Teams, Discord, etc.)?")
    print("Trying camera at index 1 instead...")

    # --- If camera 0 failed, try camera 1 ---
    camera_index = 1
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"❌ ERROR: Cannot open camera at index {camera_index} either.")
        exit()  # Exit the script

print(f"✅ SUCCESS: Camera at index {camera_index} opened successfully.")
print("A window should appear. Press 'q' to quit.")

# --- If successful, show the camera feed ---
while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Can't receive frame (stream end?). Exiting ...")
        break

    # Display the resulting frame
    cv2.imshow('Camera Test - Press Q to Quit', frame)

    if cv2.waitKey(1) == ord('q'):
        break

# When everything done, release the capture
cap.release()
cv2.destroyAllWindows()
print("Script finished.")