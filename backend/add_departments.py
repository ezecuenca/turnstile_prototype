#!/usr/bin/env python3
"""
Script to add department data to the database
"""

from database import SessionLocal, engine
import models

def add_departments():
    """Add the specified departments to the database"""
    db = SessionLocal()
    
    try:
        # List of departments to add
        departments = [
            'Computer Studies Program',
            'Arts and Science Program',
            'Teachers Education Program',
            'Criminal Justice Education Program',
            'Nursing Program',
            'Accountancy Program',
            'Tourism and Hospitality Management Program'
        ]
        
        print("Adding departments to the database...")
        
        for dept_name in departments:
            # Check if department already exists
            existing_dept = db.query(models.Department).filter(models.Department.name == dept_name).first()
            
            if not existing_dept:
                # Create new department
                new_dept = models.Department(name=dept_name)
                db.add(new_dept)
                print(f"[OK] Added: {dept_name}")
            else:
                print(f"[EXISTS] Already exists: {dept_name}")
        
        # Commit all changes
        db.commit()
        print(f"\n[SUCCESS] Successfully added {len(departments)} departments!")
        
        # Display all departments
        print("\n[DEPARTMENTS] Current departments in database:")
        all_departments = db.query(models.Department).all()
        for dept in all_departments:
            print(f"  {dept.id}: {dept.name}")
            
    except Exception as e:
        print(f"[ERROR] Error adding departments: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    add_departments()
