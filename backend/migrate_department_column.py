#!/usr/bin/env python3
"""
Migration script to update users table from department string to department_id foreign key
"""

from database import SessionLocal, engine
import models
from sqlalchemy import text

def migrate_department_column():
    """Migrate from department string column to department_id foreign key"""
    db = SessionLocal()
    
    try:
        print("Starting department column migration...")
        
        # Check if department_id column already exists
        result = db.execute(text("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'department_id'
        """))
        
        department_id_exists = result.fetchone() is not None
        
        if not department_id_exists:
            print("Adding department_id column...")
            # Add the new department_id column
            db.execute(text("ALTER TABLE users ADD COLUMN department_id INT NULL"))
            db.commit()
            print("[OK] department_id column added")
        else:
            print("[OK] department_id column already exists")
        
        # Check if old department column exists
        result = db.execute(text("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'department'
        """))
        
        old_department_exists = result.fetchone() is not None
        
        if old_department_exists:
            print("Migrating data from department to department_id...")
            
            # Get all users with their current department values
            users = db.execute(text("SELECT id, department FROM users WHERE department IS NOT NULL"))
            
            migrated_count = 0
            for user_id, department_name in users:
                if department_name:
                    # Find matching department in the department table
                    dept_result = db.execute(text("SELECT id FROM department WHERE name = :name"), 
                                           {"name": department_name})
                    dept_row = dept_result.fetchone()
                    
                    if dept_row:
                        # Update user with department_id
                        db.execute(text("UPDATE users SET department_id = :dept_id WHERE id = :user_id"), 
                                 {"dept_id": dept_row[0], "user_id": user_id})
                        migrated_count += 1
                        print(f"  Migrated user {user_id}: '{department_name}' -> department_id {dept_row[0]}")
                    else:
                        # Create new department if it doesn't exist
                        db.execute(text("INSERT INTO department (name) VALUES (:name)"), 
                                 {"name": department_name})
                        new_dept_id = db.execute(text("SELECT LAST_INSERT_ID()")).fetchone()[0]
                        db.execute(text("UPDATE users SET department_id = :dept_id WHERE id = :user_id"), 
                                 {"dept_id": new_dept_id, "user_id": user_id})
                        migrated_count += 1
                        print(f"  Created and migrated user {user_id}: '{department_name}' -> department_id {new_dept_id}")
            
            db.commit()
            print(f"[OK] Migrated {migrated_count} users")
            
            # Remove the old department column
            print("Removing old department column...")
            db.execute(text("ALTER TABLE users DROP COLUMN department"))
            db.commit()
            print("[OK] Old department column removed")
        else:
            print("[OK] Old department column already removed")
        
        # Verify the migration
        print("\nVerifying migration...")
        result = db.execute(text("""
            SELECT u.id, u.full_name, d.name as department_name 
            FROM users u 
            LEFT JOIN department d ON u.department_id = d.id 
            LIMIT 5
        """))
        
        print("Sample users with their departments:")
        for row in result:
            print(f"  User {row[0]}: {row[1]} -> {row[2] or 'No Department'}")
        
        print("\n[SUCCESS] Migration completed successfully!")
        
    except Exception as e:
        print(f"[ERROR] Error during migration: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    migrate_department_column()
