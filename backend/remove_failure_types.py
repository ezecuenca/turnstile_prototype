#!/usr/bin/env python3
"""
Script to remove specific failure types from the database
"""

from database import SessionLocal
import models
from sqlalchemy import text

def remove_failure_types():
    """Remove specific failure types from the database"""
    db = SessionLocal()
    
    try:
        # List of failure types to remove
        failure_types_to_remove = [
            'Face Partially Obscured',
            'Face Too Large',
            'Face Too Small',
            'Blurry Image'
        ]
        
        print("Removing specified failure types from the database...")
        
        removed_count = 0
        for failure_type_name in failure_types_to_remove:
            # Check if any failed_scans are using this failure type
            result = db.execute(text("""
                SELECT COUNT(*) 
                FROM failed_scans fs
                JOIN failure_types ft ON fs.failure_type_id = ft.id
                WHERE ft.name = :name
            """), {"name": failure_type_name})
            
            usage_count = result.fetchone()[0]
            
            if usage_count > 0:
                print(f"[WARNING] Cannot remove '{failure_type_name}' - {usage_count} failed scans are using it")
            else:
                # Safe to delete
                failure_type = db.query(models.FailureType).filter(models.FailureType.name == failure_type_name).first()
                
                if failure_type:
                    db.delete(failure_type)
                    removed_count += 1
                    print(f"[OK] Removed: {failure_type_name} (ID: {failure_type.id})")
                else:
                    print(f"[NOT FOUND] {failure_type_name} does not exist")
        
        # Commit all changes
        db.commit()
        print(f"\n[SUCCESS] Successfully removed {removed_count} failure types!")
        
        # Display remaining failure types
        print("\n[FAILURE TYPES] Remaining failure types in database:")
        all_failure_types = db.query(models.FailureType).order_by(models.FailureType.id).all()
        for failure_type in all_failure_types:
            print(f"  {failure_type.id}: {failure_type.name}")
        
        print(f"\nTotal failure types: {len(all_failure_types)}")
            
    except Exception as e:
        print(f"[ERROR] Error removing failure types: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    remove_failure_types()
