#!/usr/bin/env python3
"""
Test Script for JSON Image Functionality
Demonstrates how images are converted to/from JSON format
"""

import json
import requests
from image_utils import ImageJSONConverter
import os

def test_image_conversion():
    """Test basic image to JSON conversion"""
    print("🧪 Testing Image to JSON Conversion")
    print("=" * 50)
    
    # Test with Patricia's image
    test_image_path = "database/Patricia Wannie Perez/Patricia Wannie Perez.jpg"
    
    if os.path.exists(test_image_path):
        print(f"📸 Converting: {test_image_path}")
        
        # Convert to JSON
        image_json = ImageJSONConverter.image_file_to_json(test_image_path)
        
        if image_json:
            print("\n📋 JSON Image Object Structure:")
            print(f"   Data: Base64 string ({len(image_json['data'])} characters)")
            print(f"   Format: {image_json['metadata']['format']}")
            print(f"   Dimensions: {image_json['metadata']['width']}x{image_json['metadata']['height']}")
            print(f"   Size: {image_json['metadata']['size_bytes']} bytes")
            print(f"   MIME Type: {image_json['metadata']['mime_type']}")
            
            # Create data URI for direct HTML use
            data_uri = ImageJSONConverter.create_data_uri(image_json)
            print(f"\n🔗 Data URI created (length: {len(data_uri)})")
            print(f"   Preview: {data_uri[:50]}...")
            
            # Save JSON to file for inspection
            json_file_path = "test_image_json.json"
            with open(json_file_path, 'w') as f:
                json.dump(image_json, f, indent=2)
            print(f"\n💾 JSON saved to: {json_file_path}")
            
            return True
        else:
            print("❌ Failed to convert image")
            return False
    else:
        print(f"❌ Test image not found: {test_image_path}")
        return False

def test_api_endpoints():
    """Test the new JSON API endpoints"""
    print("\n🌐 Testing JSON API Endpoints")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test 1: Get users with JSON images
    try:
        print("📋 Testing /get_users_json endpoint...")
        response = requests.get(f"{base_url}/get_users_json", timeout=10)
        
        if response.status_code == 200:
            users_data = response.json()
            print(f"✅ Retrieved {len(users_data)} users with JSON images")
            
            # Show first user's image data
            if users_data and users_data[0].get('image_json'):
                first_user = users_data[0]
                image_json = first_user['image_json']
                print(f"\n👤 First user: {first_user['full_name']}")
                print(f"   Image format: {image_json['metadata']['format']}")
                print(f"   Image size: {image_json['metadata']['width']}x{image_json['metadata']['height']}")
                print(f"   Base64 length: {len(image_json['data'])} chars")
            
            return True
        else:
            print(f"❌ API request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def demonstrate_frontend_usage():
    """Show how to use JSON images in frontend"""
    print("\n🎨 Frontend Usage Examples")
    print("=" * 50)
    
    print("📝 JavaScript code for handling JSON images:")
    print("""
    // 1. Display image from JSON data
    function displayImageFromJSON(imageJSON) {
        const dataURI = `data:${imageJSON.metadata.mime_type};base64,${imageJSON.data}`;
        const imgElement = document.getElementById('userPhoto');
        imgElement.src = dataURI;
    }
    
    // 2. Get image metadata
    function getImageInfo(imageJSON) {
        return {
            width: imageJSON.metadata.width,
            height: imageJSON.metadata.height,
            format: imageJSON.metadata.format,
            sizeKB: Math.round(imageJSON.metadata.size_bytes / 1024)
        };
    }
    
    // 3. Convert captured image to JSON for API
    function convertCapturedImageToJSON(canvas) {
        return new Promise((resolve) => {
            canvas.toBlob((blob) => {
                const reader = new FileReader();
                reader.onload = () => {
                    const base64 = reader.result.split(',')[1];
                    resolve({
                        data: base64,
                        metadata: {
                            width: canvas.width,
                            height: canvas.height,
                            format: 'jpeg',
                            mime_type: 'image/jpeg'
                        },
                        encoding: 'base64'
                    });
                };
                reader.readAsDataURL(blob);
            }, 'image/jpeg', 0.9);
        });
    }
    """)

def main():
    """Main test function"""
    print("🚀 JSON IMAGE SYSTEM TEST")
    print("=" * 60)
    
    # Test 1: Basic conversion
    conversion_success = test_image_conversion()
    
    # Test 2: API endpoints (if server is running)
    if conversion_success:
        api_success = test_api_endpoints()
        
        # Test 3: Show frontend usage
        demonstrate_frontend_usage()
        
        if conversion_success and api_success:
            print("\n🎉 All tests passed! JSON image system is ready.")
            print("\n📋 What you can do now:")
            print("   • Use /get_users_json for Base64 encoded user images")
            print("   • Use /verify_json for complete JSON responses")
            print("   • Display images directly in frontend without file paths")
            print("   • Store/transmit images as pure JSON data")
        else:
            print("\n⚠️  Some tests failed. Check server status.")
    else:
        print("\n❌ Image conversion failed. Check image files.")

if __name__ == "__main__":
    main()
