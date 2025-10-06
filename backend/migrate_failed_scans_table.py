#!/usr/bin/env python3
"""
Script to migrate failed_scans table from failure_type enum to failure_type_id foreign key
"""

from database import SessionLocal, engine
import models
from sqlalchemy import text

def migrate_failed_scans_table():
    """Migrate failed_scans table from enum to foreign key"""
    db = SessionLocal()
    
    try:
        print("Starting failed_scans table migration...")
        
        # Check current table structure
        print("\n1. Current failed_scans table structure:")
        result = db.execute(text("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'failed_scans'
            ORDER BY ORDINAL_POSITION
        """))
        
        for row in result:
            print(f"  {row[0]}: {row[1]} ({'NULL' if row[2] == 'YES' else 'NOT NULL'}) {row[3] if row[3] else ''}")
        
        # Check if failure_type_id column exists
        result = db.execute(text("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'failed_scans' 
            AND COLUMN_NAME = 'failure_type_id'
        """))
        
        failure_type_id_exists = result.fetchone() is not None
        
        if not failure_type_id_exists:
            print("\n2. Adding failure_type_id column...")
            # Add the new failure_type_id column
            db.execute(text("ALTER TABLE failed_scans ADD COLUMN failure_type_id INT NULL"))
            db.commit()
            print("[OK] failure_type_id column added")
        else:
            print("\n2. [OK] failure_type_id column already exists")
        
        # Check if old failure_type column exists
        result = db.execute(text("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'face_recognition' 
            AND TABLE_NAME = 'failed_scans' 
            AND COLUMN_NAME = 'failure_type'
        """))
        
        old_failure_type_exists = result.fetchone() is not None
        
        if old_failure_type_exists:
            print("\n3. Migrating data from failure_type to failure_type_id...")
            
            # Get all failed_scans with their current failure_type values
            failed_scans = db.execute(text("SELECT id, failure_type FROM failed_scans WHERE failure_type IS NOT NULL"))
            
            migrated_count = 0
            for scan_id, failure_type_enum in failed_scans:
                if failure_type_enum:
                    # Map enum values to failure type names
                    enum_to_name = {
                        'no_face_detected': 'No Face Detected',
                        'face_mismatch': 'Face Mismatch',
                        'id_not_found': 'ID Not Found',
                        'multiple_faces': 'Multiple Faces Detected',
                        'poor_image_quality': 'Poor Image Quality',
                        'system_error': 'System Error',
                        'spoofing_detected': 'Spoofing Detected'
                    }
                    
                    failure_type_name = enum_to_name.get(failure_type_enum, failure_type_enum.replace('_', ' ').title())
                    
                    # Find matching failure type in the failure_types table
                    dept_result = db.execute(text("SELECT id FROM failure_types WHERE name = :name"), 
                                           {"name": failure_type_name})
                    failure_type_row = dept_result.fetchone()
                    
                    if failure_type_row:
                        # Update failed_scan with failure_type_id
                        db.execute(text("UPDATE failed_scans SET failure_type_id = :type_id WHERE id = :scan_id"), 
                                 {"type_id": failure_type_row[0], "scan_id": scan_id})
                        migrated_count += 1
                        print(f"  Migrated scan {scan_id}: '{failure_type_enum}' -> failure_type_id {failure_type_row[0]}")
                    else:
                        # Create new failure type if it doesn't exist
                        db.execute(text("INSERT INTO failure_types (name) VALUES (:name)"), 
                                 {"name": failure_type_name})
                        new_type_id = db.execute(text("SELECT LAST_INSERT_ID()")).fetchone()[0]
                        db.execute(text("UPDATE failed_scans SET failure_type_id = :type_id WHERE id = :scan_id"), 
                                 {"type_id": new_type_id, "scan_id": scan_id})
                        migrated_count += 1
                        print(f"  Created and migrated scan {scan_id}: '{failure_type_enum}' -> failure_type_id {new_type_id}")
            
            db.commit()
            print(f"[OK] Migrated {migrated_count} failed scans")
            
            # Remove the old failure_type column
            print("\n4. Removing old failure_type column...")
            db.execute(text("ALTER TABLE failed_scans DROP COLUMN failure_type"))
            db.commit()
            print("[OK] Old failure_type column removed")
        else:
            print("\n3. [OK] Old failure_type column already removed")
        
        # Add foreign key constraint
        print("\n5. Adding foreign key constraint...")
        try:
            db.execute(text("""
                ALTER TABLE failed_scans 
                ADD CONSTRAINT fk_failed_scans_failure_type 
                FOREIGN KEY (failure_type_id) REFERENCES failure_types(id)
            """))
            db.commit()
            print("[OK] Foreign key constraint added")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("[OK] Foreign key constraint already exists")
            else:
                print(f"[WARNING] Could not add foreign key constraint: {e}")
        
        # Verify the migration
        print("\n6. Verifying migration...")
        result = db.execute(text("""
            SELECT fs.id, fs.scanned_id, ft.name as failure_type_name 
            FROM failed_scans fs 
            LEFT JOIN failure_types ft ON fs.failure_type_id = ft.id 
            LIMIT 5
        """))
        
        print("Sample failed scans with their failure types:")
        for row in result:
            print(f"  Scan {row[0]}: {row[1] or 'N/A'} -> {row[2] or 'No Failure Type'}")
        
        print("\n[SUCCESS] Failed scans migration completed!")
        
    except Exception as e:
        print(f"[ERROR] Error during migration: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    migrate_failed_scans_table()
