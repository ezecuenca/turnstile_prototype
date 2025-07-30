import cv2


def find_available_cameras():
    """
    Scans for available camera indices and prints them.
    """
    print("Scanning for available cameras...")
    available_cameras = []
    # Check indices from 0 to 9
    for i in range(10):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            print(f"  ✅ Camera index {i} is available and working.")
            available_cameras.append(i)
            # IMPORTANT: Release the camera so it can be used by other programs
            cap.release()

    if not available_cameras:
        print("\nNo cameras found! Please check your USB connection and drivers.")
    else:
        print(f"\nConclusion: Your computer has camera(s) at indices: {available_cameras}")


if __name__ == "__main__":
    find_available_cameras()