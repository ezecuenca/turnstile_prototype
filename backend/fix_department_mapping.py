#!/usr/bin/env python3
"""
Script to fix department mapping - map users to correct department IDs
"""

from database import SessionLocal
import models
from sqlalchemy import text

def fix_department_mapping():
    """Fix department mapping to use correct department IDs"""
    db = SessionLocal()
    
    try:
        print("Fixing department mapping...")
        
        # First, let's see what we have
        print("\n1. Current users and their departments:")
        users = db.query(models.User).join(models.Department, models.User.department_id == models.Department.id, isouter=True).all()
        for user in users:
            dept_name = user.department.name if user.department else "No Department"
            print(f"  User {user.id}: {user.full_name} -> {dept_name} (dept_id: {user.department_id})")
        
        print("\n2. Available departments:")
        departments = db.query(models.Department).all()
        for dept in departments:
            print(f"  {dept.id}: {dept.name}")
        
        # Fix the mappings
        print("\n3. Fixing department mappings...")
        
        # Map users to correct department IDs
        mappings = {
            # User ID: Correct Department ID
            1: 1,  # Patricia -> Computer Studies Program
            2: 6,  # Nino -> Accountancy Program  
            3: 3,  # Ezekiel -> Teachers Education Program
            4: 6,  # Armandy -> Accountancy Program (not Accountancy Department)
        }
        
        for user_id, correct_dept_id in mappings.items():
            # Update user's department_id
            db.execute(text("UPDATE users SET department_id = :dept_id WHERE id = :user_id"), 
                     {"dept_id": correct_dept_id, "user_id": user_id})
            print(f"  Updated user {user_id} to department_id {correct_dept_id}")
        
        db.commit()
        
        # Remove the duplicate departments that were created during migration
        print("\n4. Cleaning up duplicate departments...")
        duplicate_departments = [8, 9]  # IDs created during migration
        
        for dept_id in duplicate_departments:
            # Check if any users are still using this department
            result = db.execute(text("SELECT COUNT(*) FROM users WHERE department_id = :dept_id"), 
                              {"dept_id": dept_id})
            count = result.fetchone()[0]
            
            if count == 0:
                # Safe to delete
                db.execute(text("DELETE FROM department WHERE id = :dept_id"), 
                         {"dept_id": dept_id})
                print(f"  Removed duplicate department {dept_id}")
            else:
                print(f"  Warning: Department {dept_id} still has {count} users")
        
        db.commit()
        
        # Verify the fix
        print("\n5. Verification after fix:")
        users = db.query(models.User).join(models.Department, models.User.department_id == models.Department.id, isouter=True).all()
        for user in users:
            dept_name = user.department.name if user.department else "No Department"
            print(f"  User {user.id}: {user.full_name} -> {dept_name} (dept_id: {user.department_id})")
        
        print("\n6. Final department list:")
        departments = db.query(models.Department).all()
        for dept in departments:
            print(f"  {dept.id}: {dept.name}")
        
        print("\n[SUCCESS] Department mapping fixed!")
        
    except Exception as e:
        print(f"[ERROR] Error fixing department mapping: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    fix_department_mapping()
