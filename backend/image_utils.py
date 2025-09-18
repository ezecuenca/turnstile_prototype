#!/usr/bin/env python3
"""
Image Utilities for JSON Format Conversion
Handles Base64 encoding/decoding and image metadata
"""

import base64
import cv2
import numpy as np
from PIL import Image
import io
import os
from typing import Dict, Optional, Tuple

class ImageJSONConverter:
    """
    Utility class for converting images to/from JSON format using Base64 encoding
    """
    
    @staticmethod
    def image_file_to_json(file_path: str) -> Optional[Dict]:
        """
        Convert an image file to JSON format with Base64 encoding and metadata
        
        Args:
            file_path (str): Path to the image file
            
        Returns:
            Dict: JSON object with image data and metadata, or None if failed
        """
        try:
            if not os.path.exists(file_path):
                print(f"❌ Image file not found: {file_path}")
                return None
            
            # Read image file
            with open(file_path, 'rb') as image_file:
                image_bytes = image_file.read()
            
            # Get image metadata using PIL
            image = Image.open(file_path)
            
            # Convert to Base64
            base64_string = base64.b64encode(image_bytes).decode('utf-8')
            
            # Create JSON object
            image_json = {
                "data": base64_string,
                "metadata": {
                    "filename": os.path.basename(file_path),
                    "format": image.format.lower() if image.format else "unknown",
                    "width": image.width,
                    "height": image.height,
                    "mode": image.mode,
                    "size_bytes": len(image_bytes),
                    "mime_type": f"image/{image.format.lower()}" if image.format else "image/jpeg"
                },
                "encoding": "base64"
            }
            
            print(f"✅ Converted {file_path} to JSON format ({len(base64_string)} chars)")
            return image_json
            
        except Exception as e:
            print(f"❌ Error converting image to JSON: {e}")
            return None
    
    @staticmethod
    def json_to_image_bytes(image_json: Dict) -> Optional[bytes]:
        """
        Convert JSON image data back to image bytes
        
        Args:
            image_json (Dict): JSON object with Base64 image data
            
        Returns:
            bytes: Image bytes, or None if failed
        """
        try:
            if "data" not in image_json:
                print("❌ No image data found in JSON")
                return None
            
            # Decode Base64 to bytes
            image_bytes = base64.b64decode(image_json["data"])
            
            print(f"✅ Converted JSON to image bytes ({len(image_bytes)} bytes)")
            return image_bytes
            
        except Exception as e:
            print(f"❌ Error converting JSON to image: {e}")
            return None
    
    @staticmethod
    def numpy_array_to_json(image_array: np.ndarray) -> Optional[Dict]:
        """
        Convert OpenCV/NumPy image array to JSON format
        
        Args:
            image_array (np.ndarray): OpenCV image array
            
        Returns:
            Dict: JSON object with image data and metadata
        """
        try:
            # Convert to JPEG bytes
            success, buffer = cv2.imencode('.jpg', image_array, [cv2.IMWRITE_JPEG_QUALITY, 90])
            if not success:
                print("❌ Failed to encode image array")
                return None
            
            image_bytes = buffer.tobytes()
            
            # Convert to Base64
            base64_string = base64.b64encode(image_bytes).decode('utf-8')
            
            # Create JSON object
            image_json = {
                "data": base64_string,
                "metadata": {
                    "width": image_array.shape[1],
                    "height": image_array.shape[0],
                    "channels": image_array.shape[2] if len(image_array.shape) > 2 else 1,
                    "dtype": str(image_array.dtype),
                    "format": "jpeg",
                    "size_bytes": len(image_bytes),
                    "mime_type": "image/jpeg"
                },
                "encoding": "base64",
                "source": "opencv_array"
            }
            
            print(f"✅ Converted NumPy array to JSON format")
            return image_json
            
        except Exception as e:
            print(f"❌ Error converting array to JSON: {e}")
            return None
    
    @staticmethod
    def json_to_numpy_array(image_json: Dict) -> Optional[np.ndarray]:
        """
        Convert JSON image data to OpenCV/NumPy array
        
        Args:
            image_json (Dict): JSON object with Base64 image data
            
        Returns:
            np.ndarray: OpenCV image array, or None if failed
        """
        try:
            # Get image bytes
            image_bytes = ImageJSONConverter.json_to_image_bytes(image_json)
            if image_bytes is None:
                return None
            
            # Convert bytes to NumPy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            image_array = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image_array is None:
                print("❌ Failed to decode image array")
                return None
            
            print(f"✅ Converted JSON to NumPy array {image_array.shape}")
            return image_array
            
        except Exception as e:
            print(f"❌ Error converting JSON to array: {e}")
            return None
    
    @staticmethod
    def create_data_uri(image_json: Dict) -> str:
        """
        Create a data URI from JSON image data for direct use in HTML/CSS
        
        Args:
            image_json (Dict): JSON object with Base64 image data
            
        Returns:
            str: Data URI string
        """
        try:
            mime_type = image_json.get("metadata", {}).get("mime_type", "image/jpeg")
            base64_data = image_json.get("data", "")
            
            data_uri = f"data:{mime_type};base64,{base64_data}"
            print(f"✅ Created data URI ({len(data_uri)} chars)")
            return data_uri
            
        except Exception as e:
            print(f"❌ Error creating data URI: {e}")
            return ""

def test_image_conversion():
    """Test the image conversion functionality"""
    print("🧪 Testing Image JSON Conversion")
    print("=" * 50)
    
    converter = ImageJSONConverter()
    
    # Test with a sample image (if exists)
    test_image_path = "database/Patricia Wannie Perez/Patricia Wannie Perez.jpg"
    
    if os.path.exists(test_image_path):
        print(f"📸 Testing with: {test_image_path}")
        
        # Convert to JSON
        image_json = converter.image_file_to_json(test_image_path)
        
        if image_json:
            print(f"📋 Image JSON metadata:")
            print(f"   Format: {image_json['metadata']['format']}")
            print(f"   Dimensions: {image_json['metadata']['width']}x{image_json['metadata']['height']}")
            print(f"   Size: {image_json['metadata']['size_bytes']} bytes")
            print(f"   Base64 length: {len(image_json['data'])} characters")
            
            # Create data URI
            data_uri = converter.create_data_uri(image_json)
            print(f"✅ Data URI created (length: {len(data_uri)})")
            
            # Test conversion back to bytes
            recovered_bytes = converter.json_to_image_bytes(image_json)
            if recovered_bytes:
                print(f"✅ Successfully converted back to bytes ({len(recovered_bytes)} bytes)")
            
            return image_json
        else:
            print("❌ Failed to convert image to JSON")
    else:
        print(f"⚠️  Test image not found: {test_image_path}")
    
    return None

if __name__ == "__main__":
    test_image_conversion()
