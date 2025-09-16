#!/usr/bin/env python3
"""
Face Recognition System API Tester
Alternative to Postman for testing your API endpoints
"""

import requests
import json
import os
from datetime import datetime

class APITester:
    def __init__(self, base_url="http://127.0.0.1:8000", db_password="admin123"):
        self.base_url = base_url
        self.db_password = db_password
        self.session = requests.Session()
        self.results = []
    
    def test_endpoint(self, method, endpoint, data=None, files=None, description=""):
        """Test a single API endpoint"""
        url = f"{self.base_url}{endpoint}"
        
        print(f"\n{'='*60}")
        print(f"🧪 Testing: {method} {endpoint}")
        print(f"📝 Description: {description}")
        print(f"🔗 URL: {url}")
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, timeout=10)
            elif method.upper() == "POST":
                if files:
                    response = self.session.post(url, data=data, files=files, timeout=10)
                else:
                    response = self.session.post(url, data=data, timeout=10)
            else:
                print(f"❌ Unsupported method: {method}")
                return False
            
            # Print results
            print(f"📊 Status Code: {response.status_code}")
            print(f"⏱️  Response Time: {response.elapsed.total_seconds():.2f}s")
            
            if response.status_code == 200:
                try:
                    json_response = response.json()
                    print(f"✅ Success! Response: {json.dumps(json_response, indent=2)}")
                    self.results.append({
                        "endpoint": endpoint,
                        "method": method,
                        "status": "SUCCESS",
                        "status_code": response.status_code,
                        "response_time": response.elapsed.total_seconds()
                    })
                    return True
                except:
                    print(f"✅ Success! Response: {response.text}")
                    self.results.append({
                        "endpoint": endpoint,
                        "method": method,
                        "status": "SUCCESS",
                        "status_code": response.status_code,
                        "response_time": response.elapsed.total_seconds()
                    })
                    return True
            else:
                print(f"❌ Error! Status: {response.status_code}")
                print(f"📄 Response: {response.text}")
                self.results.append({
                    "endpoint": endpoint,
                    "method": method,
                    "status": "ERROR",
                    "status_code": response.status_code,
                    "response_time": response.elapsed.total_seconds()
                })
                return False
                
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection Error: Cannot connect to {url}")
            print("💡 Make sure your server is running!")
            self.results.append({
                "endpoint": endpoint,
                "method": method,
                "status": "CONNECTION_ERROR",
                "status_code": 0,
                "response_time": 0
            })
            return False
        except Exception as e:
            print(f"❌ Unexpected Error: {e}")
            self.results.append({
                "endpoint": endpoint,
                "method": method,
                "status": "ERROR",
                "status_code": 0,
                "response_time": 0
            })
            return False
    
    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Face Recognition API Tests")
        print(f"🌐 Base URL: {self.base_url}")
        print(f"⏰ Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Test 1: Health Check
        self.test_endpoint("GET", "/health", description="Check if server is healthy")
        
        # Test 2: Connection Test
        self.test_endpoint("GET", "/connection_test", description="Test server connection")
        
        # Test 3: Get Users
        self.test_endpoint("GET", "/get_users", description="Retrieve all users from database")
        
        # Test 4: Get Attendance Stats
        self.test_endpoint("GET", "/get_attendance_stats", description="Get attendance statistics")
        
        # Test 5: Authentication (using database password)
        auth_data = {
            "username": "admin",
            "password": self.db_password  # Using the configured database password
        }
        self.test_endpoint("POST", "/token", data=auth_data, description="Authenticate admin user")
        
        # Test 6: Ping Test (without image)
        print(f"\n{'='*60}")
        print("🧪 Testing: POST /ping_test")
        print("📝 Description: Test image upload (simulated)")
        print("⚠️  Note: This test will fail without an actual image file")
        
        # Test 7: Export CSV
        self.test_endpoint("GET", "/export/csv", description="Export attendance logs as CSV")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test results summary"""
        print(f"\n{'='*60}")
        print("📊 TEST RESULTS SUMMARY")
        print(f"{'='*60}")
        
        total_tests = len(self.results)
        successful_tests = len([r for r in self.results if r["status"] == "SUCCESS"])
        failed_tests = total_tests - successful_tests
        
        print(f"📈 Total Tests: {total_tests}")
        print(f"✅ Successful: {successful_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Success Rate: {(successful_tests/total_tests)*100:.1f}%")
        
        print(f"\n📋 Detailed Results:")
        for result in self.results:
            status_icon = "✅" if result["status"] == "SUCCESS" else "❌"
            print(f"  {status_icon} {result['method']} {result['endpoint']} - {result['status']} ({result['status_code']})")
        
        if failed_tests > 0:
            print(f"\n💡 Troubleshooting Tips:")
            print(f"   • Make sure your server is running: python run_server.py")
            print(f"   • Check if database tables exist: python create_tables.py")
            print(f"   • Verify the server URL is correct")
            print(f"   • Check server logs for error messages")

def main():
    """Main function to run the API tests"""
    print("🎯 Face Recognition System API Tester")
    print("=" * 50)
    
    # Test different URLs
    urls_to_test = [
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "http://0.0.0.0:8000"
    ]
    
    for url in urls_to_test:
        print(f"\n🔍 Testing URL: {url}")
        tester = APITester(url, db_password="admin123")
        
        # Quick connectivity test
        try:
            response = requests.get(f"{url}/health", timeout=5)
            if response.status_code == 200:
                print(f"✅ Server is accessible at {url}")
                tester.run_all_tests()
                break
            else:
                print(f"❌ Server responded with status {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to {url}")
        except Exception as e:
            print(f"❌ Error testing {url}: {e}")
    else:
        print(f"\n❌ Could not connect to any of the tested URLs")
        print(f"💡 Make sure your server is running with: python run_server.py")

if __name__ == "__main__":
    main()
