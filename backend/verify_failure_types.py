#!/usr/bin/env python3
"""
Script to verify failure types and foreign key constraints
"""

from database import SessionLocal
import models
from sqlalchemy import text

def verify_failure_types():
    """Verify failure types and foreign key constraints"""
    db = SessionLocal()
    
    try:
        print("Verifying failure types and constraints...")
        
        # Check failure_types table structure
        print("\n1. Checking failure_types table structure:")
        result = db.execute(text("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'failure_types'
            ORDER BY ORDINAL_POSITION
        """))
        
        for row in result:
            print(f"  {row[0]}: {row[1]} ({'NULL' if row[2] == 'YES' else 'NOT NULL'}) {row[3] if row[3] else ''}")
        
        # Check foreign key constraints on failed_scans
        print("\n2. Checking foreign key constraints on failed_scans:")
        result = db.execute(text("""
            SELECT 
                CONSTRAINT_NAME,
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'failed_scans'
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """))
        
        for row in result:
            print(f"  {row[0]}: {row[1]} -> {row[2]}.{row[3]}")
        
        # Display all failure types
        print("\n3. Available failure types:")
        failure_types = db.query(models.FailureType).all()
        for failure_type in failure_types:
            print(f"  {failure_type.id}: {failure_type.name}")
        
        # Test the foreign key constraint
        print("\n4. Testing foreign key constraint...")
        try:
            # This should fail - trying to insert with invalid failure_type_id
            db.execute(text("INSERT INTO failed_scans (scanned_id, failure_type_id, failure_reason, timestamp) VALUES ('TEST-001', 999, 'Test failure', NOW())"))
            print("[ERROR] Foreign key constraint is not working!")
        except Exception as e:
            if "foreign key constraint" in str(e).lower():
                print("[OK] Foreign key constraint is working correctly")
            else:
                print(f"[WARNING] Unexpected error: {e}")
        
        # Show sample failed_scans if any exist
        print("\n5. Sample failed scans (if any):")
        failed_scans = db.query(models.FailedScan).join(models.FailureType, models.FailedScan.failure_type_id == models.FailureType.id, isouter=True).limit(5).all()
        
        if failed_scans:
            for scan in failed_scans:
                failure_type_name = scan.failure_type_rel.name if scan.failure_type_rel else "Unknown"
                print(f"  Scan {scan.id}: {scan.scanned_id or 'N/A'} -> {failure_type_name}")
        else:
            print("  No failed scans found in database")
        
        print("\n[SUCCESS] Failure types verification completed!")
        
    except Exception as e:
        print(f"[ERROR] Error during verification: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_failure_types()
