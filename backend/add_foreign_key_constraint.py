#!/usr/bin/env python3
"""
Script to add the foreign key constraint for department_id
"""

from database import SessionLocal
from sqlalchemy import text

def add_foreign_key_constraint():
    """Add foreign key constraint for department_id"""
    db = SessionLocal()
    
    try:
        print("Adding foreign key constraint for department_id...")
        
        # Check if foreign key constraint already exists
        result = db.execute(text("""
            SELECT CONSTRAINT_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'users'
            AND COLUMN_NAME = 'department_id'
            AND REFERENCED_TABLE_NAME = 'department'
        """))
        
        existing_constraint = result.fetchone()
        
        if not existing_constraint:
            # Add foreign key constraint
            db.execute(text("""
                ALTER TABLE users 
                ADD CONSTRAINT fk_users_department 
                FOREIGN KEY (department_id) REFERENCES department(id)
            """))
            db.commit()
            print("[OK] Foreign key constraint added successfully")
        else:
            print("[OK] Foreign key constraint already exists")
        
        # Verify the constraint
        print("\nVerifying foreign key constraint...")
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
        
        print("Foreign key constraints on users table:")
        for row in result:
            print(f"  {row[0]}: {row[1]} -> {row[2]}.{row[3]}")
        
        # Test the constraint by trying to insert invalid data
        print("\nTesting foreign key constraint...")
        try:
            # This should fail
            db.execute(text("INSERT INTO users (folder_name, full_name, id_no, role, image_path, department_id) VALUES ('test', 'Test User', 'TEST-001', 'student', 'test.jpg', 999)"))
            print("[ERROR] Foreign key constraint is not working!")
        except Exception as e:
            if "foreign key constraint" in str(e).lower():
                print("[OK] Foreign key constraint is working correctly")
            else:
                print(f"[WARNING] Unexpected error: {e}")
        
        print("\n[SUCCESS] Foreign key constraint setup completed!")
        
    except Exception as e:
        print(f"[ERROR] Error setting up foreign key constraint: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    add_foreign_key_constraint()
