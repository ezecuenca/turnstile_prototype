# FILE: client.py

import requests
import cv2
import time

# --- CONFIGURATION ---
# IMPORTANT: REPLACE THIS WITH YOUR LAPTOP'S ACTUAL IP ADDRESS
LAPTOP_SERVER_URL = "http://192.168.0.106:8000/verify"


# ---------------------

def main():
    """
    This script runs on the Raspberry Pi. It captures data from the ID scanner
    and camera and sends it to the main server (your laptop) for processing.
    """

    # Initialize the camera connected to the Pi's USB port (usually at index 0)
    camera = cv2.VideoCapture(0)

    # Check if the camera opened successfully
    if not camera.isOpened():
        print("[ERROR] Could not open camera on the Raspberry Pi.")
        print("Please check if the camera is connected properly and enabled.")
        return

    print("✅ Client is ready. Waiting for ID scan...")
    print("---------------------------------------")

    while True:
        try:
            # 1. Listen for the ID Scanner
            # The ID scanner acts like a keyboard. The input() function will wait here
            # until an ID is scanned and the scanner "presses" Enter.
            scanned_id = input("Scan ID: ")

            # Simple validation to ignore empty scans
            if not scanned_id.strip():
                continue

            print(f"🆔 ID '{scanned_id}' scanned. Capturing image in 1 second...")
            time.sleep(1)  # A small delay to let the user position their face

            # 2. Capture an Image
            ret, frame = camera.read()
            if not ret:
                print("[ERROR] Failed to capture image from camera. Trying again.")
                continue

            print("📸 Image captured. Sending to server for verification...")

            # 3. Prepare and Send Data to the Server
            # Encode the captured image into JPEG format in memory
            _, image_buffer = cv2.imencode('.jpg', frame)

            # Prepare the data packet for the POST request
            files = {'image': ('capture.jpg', image_buffer.tobytes(), 'image/jpeg')}
            payload = {'id_no': scanned_id}

            try:
                # Send the request to the laptop's server with a 10-second timeout
                response = requests.post(LAPTOP_SERVER_URL, data=payload, files=files, timeout=10)
                response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

                result = response.json()
                status = result.get('status', 'UNKNOWN')

                print(f"SERVER RESPONSE: {status}")

                # 4. Act on the Server's Response
                if status == 'SUCCESS':
                    print("✅ Access Granted. Triggering turnstile...")
                    # --- VIRTUAL TURNSTILE TRIGGER ---
                    # In a real scenario, you would add code here to send an
                    # electrical signal to the turnstile's lock mechanism.
                    # This is usually done using the Pi's GPIO pins.
                    # For the demo, printing is sufficient.
                    # Example: trigger_turnstile()
                    # ------------------------------------
                else:
                    print("❌ Access Denied. Please try again.")

            except requests.exceptions.RequestException as e:
                print(f"[NETWORK ERROR] Could not connect to the server: {e}")

            print("---------------------------------------")
            print("✅ Client is ready. Waiting for ID scan...")

        except (KeyboardInterrupt, EOFError):
            # Handle Ctrl+C or end of input gracefully
            print("\nShutting down client.")
            break

    # Release the camera and close all windows when the loop exits
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()