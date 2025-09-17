#!/usr/bin/env python3
"""
Clean Database Script
Removes old Patricia user and related attendance logs, keeps new users
"""

from sqlalchemy.orm import Session
import models
from database import SessionLocal

def clean_database():
    """
    Clean database by removing old data and keeping new users
    """
    db = SessionLocal()

    try:
        print("🧹 Cleaning database...")

        # Find old Patricia user
        old_patricia = db.query(models.User).filter(models.User.full_name == "Patricia Wannie").first()
        
        if old_patricia:
            print(f"📋 Found old Patricia (DB ID: {old_patricia.id})")
            
            # Delete all attendance logs for old Patricia first
            attendance_logs = db.query(models.AttendanceLog).filter(models.AttendanceLog.user_id == old_patricia.id).all()
            
            if attendance_logs:
                print(f"📊 Deleting {len(attendance_logs)} attendance logs for old Patricia...")
                for log in attendance_logs:
                    db.delete(log)
                print("✅ Old attendance logs deleted")
            
            # Now we can safely delete the old Patricia user
            print(f"❌ Removing old Patricia user")
            db.delete(old_patricia)
            print("✅ Old Patricia user removed successfully")
            
            # Commit the changes
            db.commit()
            print("\n🎉 Database cleaned successfully!")
        else:
            print("ℹ️  Old Patricia user not found")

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

def show_final_users():
    """
    Display final users in the database
    """
    db = SessionLocal()
    
    try:
        print("\n📋 Final users in database:")
        print("-" * 80)
        
        users = db.query(models.User).all()
        if users:
            for i, user in enumerate(users, 1):
                print(f"👤 {i}. {user.full_name}")
                print(f"   Student ID: {user.id_no}")
                print(f"   Role: {user.role.value}")
                print(f"   Department: {user.department}")
                print(f"   Folder: {user.folder_name}")
                print(f"   Image: {user.image_path}")
                print()
        else:
            print("No users found in database.")
            
        # Show attendance log count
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
    print("🚀 DATABASE CLEANING TOOL")
    print("=" * 50)
    
    # Clean the database
    clean_database()
    
    # Show final state
    show_final_users()
