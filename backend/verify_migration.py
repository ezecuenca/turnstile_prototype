#!/usr/bin/env python3
"""
Script to verify the department migration was successful
"""

from database import SessionLocal
import models
from sqlalchemy import text

def verify_migration():
    """Verify that the users table is properly using department_id foreign key"""
    db = SessionLocal()
    
    try:
        print("Verifying department migration...")
        
        # Check table structure
        print("\n1. Checking users table structure:")
        result = db.execute(text("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'users'
            ORDER BY ORDINAL_POSITION
        """))
        
        for row in result:
            print(f"  {row[0]}: {row[1]} ({'NULL' if row[2] == 'YES' else 'NOT NULL'}) {row[3] if row[3] else ''}")
        
        # Check foreign key constraints
        print("\n2. Checking foreign key constraints:")
        result = db.execute(text("""
            SELECT 
                CONSTRAINT_NAME,
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'users'
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """))
        
        for row in result:
            print(f"  {row[0]}: {row[1]} -> {row[2]}.{row[3]}")
        
        # Check sample data with relationships
        print("\n3. Sample users with their departments:")
        users = db.query(models.User).join(models.Department, models.User.department_id == models.Department.id, isouter=True).all()
        
        for user in users:
            dept_name = user.department.name if user.department else "No Department"
            print(f"  User {user.id}: {user.full_name} -> {dept_name} (dept_id: {user.department_id})")
        
        # Check department table
        print("\n4. Available departments:")
        departments = db.query(models.Department).all()
        for dept in departments:
            print(f"  {dept.id}: {dept.name}")
        
        print("\n[SUCCESS] Migration verification completed!")
        
    except Exception as e:
        print(f"[ERROR] Error during verification: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_migration()
