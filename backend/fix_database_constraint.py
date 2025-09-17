#!/usr/bin/env python3
"""
Fix Database Constraint Issues
Handles foreign key constraints when updating users
"""

from sqlalchemy.orm import Session
import models
from database import SessionLocal

def fix_database_constraints():
    """
    Fix database constraint issues:
    1. Transfer or delete attendance logs for old Patricia user
    2. Remove duplicate Patricia user
    3. Keep the updated users
    """
    db = SessionLocal()

    try:
        print("🔧 Fixing database constraint issues...")

        # Find both Patricia users
        old_patricia = db.query(models.User).filter(models.User.full_name == "Patricia Wannie").first()
        new_patricia = db.query(models.User).filter(models.User.full_name == "Patricia Wannie Perez").first()

        if old_patricia and new_patricia:
            print(f"📋 Found old Patricia (ID: {old_patricia.id}) and new Patricia (ID: {new_patricia.id})")
            
            # Option 1: Transfer attendance logs from old to new Patricia
            attendance_logs = db.query(models.AttendanceLog).filter(models.AttendanceLog.user_id == old_patricia.id).all()
            
            if attendance_logs:
                print(f"📊 Found {len(attendance_logs)} attendance logs for old Patricia")
                print("🔄 Transferring attendance logs to new Patricia...")
                
                for log in attendance_logs:
                    log.user_id = new_patricia.id
                
                print("✅ Attendance logs transferred successfully")
            else:
                print("ℹ️  No attendance logs found for old Patricia")

            # Now we can safely delete the old Patricia user
            print(f"❌ Removing old Patricia user (ID: {old_patricia.id})")
            db.delete(old_patricia)
            print("✅ Old Patricia user removed successfully")

        elif old_patricia and not new_patricia:
            print("ℹ️  Only old Patricia found, will update her data")
            # Update the existing Patricia with new data
            old_patricia.id_no = "221000019766"
            old_patricia.full_name = "Patricia Wannie Perez"
            old_patricia.role = models.RoleEnum.student
            old_patricia.department = "Computer Science Program"
            old_patricia.folder_name = "Patricia Wannie Perez"
            old_patricia.image_path = "/database/Patricia Wannie Perez/Patricia Wannie Perez.jpg"
            print("✅ Patricia's data updated in place")

        # Also check and clean up any failed scans that might reference old users
        failed_scans = db.query(models.FailedScan).all()
        if failed_scans:
            print(f"📊 Found {len(failed_scans)} failed scan records")
            # We can keep these as they only store scanned_id as string, not foreign key
            print("ℹ️  Failed scan records are safe to keep")

        # Commit the changes
        db.commit()
        print("\n🎉 Database constraint issues fixed successfully!")

    except Exception as e:
        print(f"❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()
        # Roll back the changes in case of an error
        db.rollback()
    finally:
        # Always close the session
        db.close()
        print("🔒 Database session closed.")

def show_current_users():
    """
    Display all current users in the database
    """
    db = SessionLocal()
    
    try:
        print("\n📋 Current users in database:")
        print("-" * 80)
        
        users = db.query(models.User).all()
        if users:
            for i, user in enumerate(users, 1):
                print(f"👤 {i}. {user.full_name} (DB ID: {user.id})")
                print(f"   Student ID: {user.id_no}")
                print(f"   Role: {user.role.value}")
                print(f"   Department: {user.department}")
                print(f"   Folder: {user.folder_name}")
                print()
        else:
            print("No users found in database.")
            
        # Also show attendance log count
        total_logs = db.query(models.AttendanceLog).count()
        print(f"📊 Total attendance logs: {total_logs}")
        
        # Show failed scans count
        total_failed = db.query(models.FailedScan).count()
        print(f"❌ Total failed scans: {total_failed}")
            
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 DATABASE CONSTRAINT FIX TOOL")
    print("=" * 60)
    
    # Show current state before fix
    show_current_users()
    
    # Fix the database constraints
    fix_database_constraints()
    
    # Show final state after fix
    show_current_users()
