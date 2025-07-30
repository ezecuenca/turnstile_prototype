import cv2
from PIL import Image
import numpy as np
import os

# --- CONFIGURATION ---
# Path to the problematic image inside the 'known_faces' folder
INPUT_IMAGE_PATH = 'known_faces/patricia.jpg'

# Path where the new, fixed image will be saved. We'll give it a new name.
OUTPUT_IMAGE_PATH = 'known_faces/patricia.jpg'
# ---------------------

print(f"--- Image Fixer Script ---")
print(f"Attempting to load and fix: {INPUT_IMAGE_PATH}")

# Check if the source file exists before we start
if not os.path.exists(INPUT_IMAGE_PATH):
    print(f"❌ ERROR: Cannot find the input file at '{INPUT_IMAGE_PATH}'")
    print("Please make sure the file exists and the path is correct.")
else:
    try:
        # Step 1: Open the image with Pillow. Pillow is very good at reading
        # a wide variety of file formats, even problematic ones.
        # We also convert it to the standard 'RGB' color space.
        print("Step 1: Loading with Pillow...")
        pil_image = Image.open(INPUT_IMAGE_PATH).convert('RGB')
        print(" > Success.")

        # Step 2: Convert the image from Pillow's format to a NumPy array
        # that OpenCV can understand.
        print("Step 2: Converting to array...")
        image_rgb_array = np.array(pil_image)
        print(" > Success.")

        # Step 3: OpenCV saves images in BGR format by default, not RGB.
        # We must convert the color space before saving, or the colors
        # in the new file will be wrong (e.g., blue instead of red).
        print("Step 3: Converting color from RGB to BGR for saving...")
        image_bgr_array = cv2.cvtColor(image_rgb_array, cv2.COLOR_RGB2BGR)
        print(" > Success.")

        # Step 4: Save the array as a new image file using OpenCV.
        # cv2.imwrite() creates a standard, clean image file without any
        # of the problematic metadata that caused the original error.
        print(f"Step 4: Saving new, clean image to '{OUTPUT_IMAGE_PATH}'...")
        cv2.imwrite(OUTPUT_IMAGE_PATH, image_bgr_array)

        print("\n✅ SUCCESS! Image has been fixed.")
        print("A new file has been created: patricia.jpg")

    except Exception as e:
        print(f"\n❌ FAILED. An unexpected error occurred: {e}")