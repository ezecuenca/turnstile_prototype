import requests
import json

def test_server():
    try:
        # Test health endpoint
        response = requests.get('http://127.0.0.1:8000/health', timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused - server not accessible")
        return False
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing server connection...")
    test_server()