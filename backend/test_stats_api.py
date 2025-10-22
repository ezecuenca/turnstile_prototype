"""
Test the attendance stats API to verify it's returning correct data
"""

import requests
from datetime import datetime, timedelta

def test_stats_api():
    """Test stats API for multiple dates"""
    print("=" * 60)
    print("TESTING ATTENDANCE STATS API")
    print("=" * 60)
    
    # Test today's date
    today = datetime.now().date()
    print(f"\n1. Testing TODAY ({today}):")
    
    try:
        response = requests.get(f'http://localhost:8000/get_attendance_stats?date={today}')
        if response.ok:
            data = response.json()
            print(f"   [OK] Response received:")
            print(f"      Date: {data.get('date')}")
            print(f"      Total Entries: {data.get('total_entries')}")
            print(f"      Students: {data.get('students_entered')}")
            print(f"      Staff: {data.get('staff_entered')}")
            print(f"      Failed Scans: {data.get('failed_scans')}")
        else:
            print(f"   [ERROR] HTTP {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    # Test yesterday
    yesterday = today - timedelta(days=1)
    print(f"\n2. Testing YESTERDAY ({yesterday}):")
    
    try:
        response = requests.get(f'http://localhost:8000/get_attendance_stats?date={yesterday}')
        if response.ok:
            data = response.json()
            print(f"   [OK] Response received:")
            print(f"      Date: {data.get('date')}")
            print(f"      Total Entries: {data.get('total_entries')}")
            print(f"      Students: {data.get('students_entered')}")
            print(f"      Staff: {data.get('staff_entered')}")
            print(f"      Failed Scans: {data.get('failed_scans')}")
        else:
            print(f"   [ERROR] HTTP {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    # Test October 23, 2025 (the date in the database)
    test_date = "2025-10-23"
    print(f"\n3. Testing SPECIFIC DATE ({test_date}) - Database shows data for this date:")
    
    try:
        response = requests.get(f'http://localhost:8000/get_attendance_stats?date={test_date}')
        if response.ok:
            data = response.json()
            print(f"   [OK] Response received:")
            print(f"      Date: {data.get('date')}")
            print(f"      Total Entries: {data.get('total_entries')}")
            print(f"      Students: {data.get('students_entered')}")
            print(f"      Staff: {data.get('staff_entered')}")
            print(f"      Failed Scans: {data.get('failed_scans')}")
            
            if data.get('total_entries') > 0:
                print(f"\n   [SUCCESS] Found {data.get('total_entries')} entries!")
            else:
                print(f"\n   [WARNING] No data found for this date (but database shows data)")
        else:
            print(f"   [ERROR] HTTP {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    # Test without date parameter (should use today)
    print(f"\n4. Testing WITHOUT date parameter (should default to today):")
    
    try:
        response = requests.get('http://localhost:8000/get_attendance_stats')
        if response.ok:
            data = response.json()
            print(f"   [OK] Response received:")
            print(f"      Date: {data.get('date')}")
            print(f"      Total Entries: {data.get('total_entries')}")
            print(f"      Students: {data.get('students_entered')}")
            print(f"      Staff: {data.get('staff_entered')}")
            print(f"      Failed Scans: {data.get('failed_scans')}")
        else:
            print(f"   [ERROR] HTTP {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print("\nThe frontend is fetching stats for 2025-10-22 (yesterday)")
    print("But your database has data for 2025-10-23 (today)")
    print("\nPossible causes:")
    print("  1. System date/time is incorrect")
    print("  2. Timezone mismatch between frontend and database")
    print("  3. Frontend is using wrong date calculation")
    print("\nCurrent system date:", datetime.now())
    print("=" * 60)

if __name__ == "__main__":
    test_stats_api()

