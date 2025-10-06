#!/usr/bin/env python3
"""
Script to add failure type data to the database
"""

from database import SessionLocal, engine
import models

def add_failure_types():
    """Add failure types to the database"""
    db = SessionLocal()
    
    try:
        # List of failure types to add
        failure_types = [
            'No Face Detected',
            'Face Mismatch',
            'ID Not Found',
            'Multiple Faces Detected',
            'Poor Image Quality',
            'System Error',
            'Spoofing Detected',
            'Camera Error',
            'Network Timeout',
            'Invalid Image Format',
            'Face Too Small',
            'Face Too Large',
            'Blurry Image',
            'Low Light Conditions',
            'Face Partially Obscured',
            'Database Connection Error',
            'Authentication Failed',
            'Hardware Malfunction'
        ]
        
        print("Adding failure types to the database...")
        
        added_count = 0
        for failure_type_name in failure_types:
            # Check if failure type already exists
            existing_type = db.query(models.FailureType).filter(models.FailureType.name == failure_type_name).first()
            
            if not existing_type:
                # Create new failure type
                new_type = models.FailureType(name=failure_type_name)
                db.add(new_type)
                added_count += 1
                print(f"[OK] Added: {failure_type_name}")
            else:
                print(f"[EXISTS] Already exists: {failure_type_name}")
        
        # Commit all changes
        db.commit()
        print(f"\n[SUCCESS] Successfully added {added_count} new failure types!")
        
        # Display all failure types
        print("\n[FAILURE TYPES] Current failure types in database:")
        all_failure_types = db.query(models.FailureType).all()
        for failure_type in all_failure_types:
            print(f"  {failure_type.id}: {failure_type.name}")
        
        print(f"\nTotal failure types: {len(all_failure_types)}")
            
    except Exception as e:
        print(f"[ERROR] Error adding failure types: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    add_failure_types()
