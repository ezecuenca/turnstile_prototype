"""
Safely Delete User and All Related Data
========================================
This script deletes a user and all their related records:
- Attendance logs
- Failed scans
- Physical folder in database/
- Image in static/images/

Usage:
    # Delete single user
    python delete_user_safely.py "User Name"
    python delete_user_safely.py "221000019766"  # ID number
    
    # Delete multiple users (comma-separated)
    python delete_user_safely.py "User1, User2, User3"
    
    # Delete multiple users (space-separated)
    python delete_user_safely.py "User1" "User2" "User3"
    
    # Delete all users (with confirmation)
    python delete_user_safely.py --all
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

def delete_multiple_users(user_identifiers):
    """
    Delete multiple users at once
    user_identifiers: list of user identifiers (names, IDs, or RFID UIDs)
    """
    print("=" * 70)
    print("🗑️  BATCH USER DELETION")
    print("=" * 70)
    print(f"Deleting {len(user_identifiers)} user(s)...")
    print()
    
    success_count = 0
    failed_count = 0
    failed_users = []
    
    for i, identifier in enumerate(user_identifiers, 1):
        identifier = identifier.strip()
        if not identifier:
            continue
            
        print(f"\n[{i}/{len(user_identifiers)}] Processing: {identifier}")
        print("-" * 70)
        
        if delete_user_safely(identifier):
            success_count += 1
        else:
            failed_count += 1
            failed_users.append(identifier)
    
    print()
    print("=" * 70)
    print("BATCH DELETION SUMMARY")
    print("=" * 70)
    print(f"✅ Successfully deleted: {success_count} user(s)")
    if failed_count > 0:
        print(f"❌ Failed to delete: {failed_count} user(s)")
        print(f"   Failed users: {', '.join(failed_users)}")
    print("=" * 70)
    
    return success_count, failed_count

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

def delete_all_users():
    """Delete all users from the database (with confirmation)"""
    db = SessionLocal()
    users = db.query(models.User).all()
    db.close()
    
    if not users:
        print("⚠️  No users found in database")
        return
    
    print("=" * 70)
    print("⚠️  WARNING: DELETE ALL USERS")
    print("=" * 70)
    print(f"This will delete {len(users)} user(s):")
    print()
    for i, user in enumerate(users, 1):
        print(f"  {i}. {user.full_name} (ID: {user.id_no})")
    print()
    print("⚠️  This action CANNOT be undone!")
    print()
    
    confirm1 = input("Type 'DELETE ALL' to confirm: ").strip()
    if confirm1 != "DELETE ALL":
        print("❌ Deletion cancelled")
        return
    
    confirm2 = input("⚠️  Are you absolutely sure? (yes/no): ").strip().lower()
    if confirm2 not in ['yes', 'y']:
        print("❌ Deletion cancelled")
        return
    
    # Collect all user identifiers
    user_identifiers = [user.full_name for user in users]
    delete_multiple_users(user_identifiers)

if __name__ == "__main__":
    import sys
    
    print("=" * 70)
    print("SAFE USER DELETION TOOL")
    print("=" * 70)
    print()
    
    if len(sys.argv) > 1:
        # Check for special flags
        if sys.argv[1] == "--all" or sys.argv[1] == "-a":
            # Delete all users
            delete_all_users()
        elif sys.argv[1] == "--list" or sys.argv[1] == "-l":
            # List all users
            list_all_users()
        else:
            # Parse user identifiers
            # Support both comma-separated and space-separated
            user_input = " ".join(sys.argv[1:])
            
            # Check if it's comma-separated
            if "," in user_input:
                user_identifiers = [u.strip() for u in user_input.split(",")]
                if len(user_identifiers) > 1:
                    print(f"🗑️  Deleting {len(user_identifiers)} users...")
                    confirm = input(f"⚠️  Are you sure? (yes/no): ").strip().lower()
                    if confirm in ['yes', 'y']:
                        delete_multiple_users(user_identifiers)
                    else:
                        print("❌ Deletion cancelled")
                else:
                    # Single user with trailing comma
                    delete_user_safely(user_identifiers[0])
            else:
                # Single user or multiple space-separated
                # Check if there are multiple arguments (space-separated names)
                if len(sys.argv) > 2:
                    # Multiple users provided as separate arguments
                    user_identifiers = sys.argv[1:]
                    print(f"🗑️  Deleting {len(user_identifiers)} users...")
                    confirm = input(f"⚠️  Are you sure? (yes/no): ").strip().lower()
                    if confirm in ['yes', 'y']:
                        delete_multiple_users(user_identifiers)
                    else:
                        print("❌ Deletion cancelled")
                else:
                    # Single user
                    delete_user_safely(user_input)
    else:
        # Interactive mode
        list_all_users()
        print()
        print("Enter user(s) to delete:")
        print("  - Single user: full name, ID number, or RFID")
        print("  - Multiple users: comma-separated (e.g., 'User1, User2, User3')")
        print("  - Or press Enter to cancel")
        user_input = input("> ").strip()
        
        if user_input:
            # Check if multiple users (comma-separated)
            if "," in user_input:
                user_identifiers = [u.strip() for u in user_input.split(",")]
                if len(user_identifiers) > 1:
                    print()
                    confirm = input(f"⚠️  Are you sure you want to delete {len(user_identifiers)} users? (yes/no): ")
                    if confirm.lower() in ['yes', 'y']:
                        delete_multiple_users(user_identifiers)
                    else:
                        print("❌ Deletion cancelled")
                else:
                    delete_user_safely(user_identifiers[0])
            else:
                # Single user
                print()
                confirm = input(f"⚠️  Are you sure you want to delete '{user_input}'? (yes/no): ")
                if confirm.lower() in ['yes', 'y']:
                    delete_user_safely(user_input)
                else:
                    print("❌ Deletion cancelled")
        else:
            print("❌ Deletion cancelled")

