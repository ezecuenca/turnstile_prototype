"""
Safely Delete User and All Related Data
========================================
This script deletes a user and all their related records:
- Attendance logs
- Failed scans
- Physical folder in database/
- Image in static/images/
"""
import os
import shutil
from database import SessionLocal
import models

def delete_user_safely(user_identifier):
    """
    Delete a user and all related data
    user_identifier can be: full_name, id_no, or rfid_uid
    """
    db = SessionLocal()
    
    try:
        # Find user by name, ID, or RFID
        user = None
        if user_identifier.isdigit() and len(user_identifier) >= 10:
            # Looks like an ID number
            user = db.query(models.User).filter(models.User.id_no == user_identifier).first()
        else:
            # Try by name first
            user = db.query(models.User).filter(models.User.full_name == user_identifier).first()
            if not user:
                # Try by RFID
                user = db.query(models.User).filter(models.User.rfid_uid == user_identifier).first()
        
        if not user:
            print(f"❌ User not found: {user_identifier}")
            return False
        
        print("=" * 70)
        print(f"🗑️  DELETING USER: {user.full_name}")
        print("=" * 70)
        print(f"ID Number: {user.id_no}")
        print(f"RFID: {user.rfid_uid}")
        print(f"Department: {user.department.name if user.department else 'N/A'}")
        print(f"Folder: {user.folder_name}")
        print(f"Image: {user.image_path}")
        print()
        
        # 1. Delete attendance logs
        attendance_count = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.user_id == user.id
        ).count()
        if attendance_count > 0:
            print(f"🗑️  Deleting {attendance_count} attendance log(s)...")
            db.query(models.AttendanceLog).filter(
                models.AttendanceLog.user_id == user.id
            ).delete()
            print(f"   ✅ Deleted {attendance_count} attendance log(s)")
        
        # 2. Delete failed scans (if any reference this user)
        # Note: failed_scans uses scanned_id (string), not user_id (FK)
        failed_count = db.query(models.FailedScan).filter(
            models.FailedScan.scanned_id == user.id_no
        ).count()
        if failed_count > 0:
            print(f"🗑️  Deleting {failed_count} failed scan(s)...")
            db.query(models.FailedScan).filter(
                models.FailedScan.scanned_id == user.id_no
            ).delete()
            print(f"   ✅ Deleted {failed_count} failed scan(s)")
        
        # 3. Delete physical folder in database/
        folder_path = f"database/{user.folder_name}"
        if os.path.exists(folder_path):
            print(f"🗑️  Deleting folder: {folder_path}")
            shutil.rmtree(folder_path)
            print(f"   ✅ Folder deleted")
        else:
            print(f"⚠️  Folder not found: {folder_path}")
        
        # 4. Delete image in static/images/
        if user.image_path:
            # Remove leading slash if present
            image_file = user.image_path.lstrip('/')
            if os.path.exists(image_file):
                print(f"🗑️  Deleting image: {image_file}")
                os.remove(image_file)
                print(f"   ✅ Image deleted")
            else:
                print(f"⚠️  Image not found: {image_file}")
        
        # 5. Delete user from database
        print(f"🗑️  Deleting user from database...")
        db.delete(user)
        db.commit()
        print(f"   ✅ User deleted from database")
        
        print()
        print("=" * 70)
        print(f"✅ User '{user.full_name}' deleted successfully!")
        print("=" * 70)
        return True
        
    except Exception as e:
        print(f"❌ Error deleting user: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

def list_all_users():
    """List all users in the database"""
    db = SessionLocal()
    users = db.query(models.User).all()
    
    print("=" * 70)
    print("ALL USERS IN DATABASE")
    print("=" * 70)
    for i, user in enumerate(users, 1):
        print(f"{i}. {user.full_name}")
        print(f"   ID: {user.id_no}")
        print(f"   RFID: {user.rfid_uid}")
        print(f"   Department: {user.department.name if user.department else 'N/A'}")
        print()
    
    db.close()
    return users

if __name__ == "__main__":
    import sys
    
    print("=" * 70)
    print("SAFE USER DELETION TOOL")
    print("=" * 70)
    print()
    
    if len(sys.argv) > 1:
        # User identifier provided as command line argument
        user_identifier = " ".join(sys.argv[1:])
        delete_user_safely(user_identifier)
    else:
        # Interactive mode
        list_all_users()
        print()
        print("Enter user to delete (full name, ID number, or RFID):")
        print("Or press Enter to cancel")
        user_input = input("> ").strip()
        
        if user_input:
            print()
            confirm = input(f"⚠️  Are you sure you want to delete '{user_input}'? (yes/no): ")
            if confirm.lower() in ['yes', 'y']:
                delete_user_safely(user_input)
            else:
                print("❌ Deletion cancelled")
        else:
            print("❌ Deletion cancelled")

