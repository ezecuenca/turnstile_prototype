#!/usr/bin/env python3
"""
Update Users Database Script
Removes Anne Hathaway and updates Patricia's data
"""

from sqlalchemy.orm import Session
import models
from database import SessionLocal

def update_users():
    """
    Update user data in the database:
    1. Remove Anne Hathaway
    2. Update Patricia's information
    """
    db = SessionLocal()

    try:
        print("🔄 Updating user database...")

        # --- Remove Anne Hathaway ---
        anne_user = db.query(models.User).filter(models.User.full_name == "Anne Hathaway").first()
        if anne_user:
            print(f"❌ Removing user: {anne_user.full_name} (ID: {anne_user.id_no})")
            db.delete(anne_user)
            print("✅ Anne Hathaway removed successfully")
        else:
            print("ℹ️  Anne Hathaway not found in database")

        # --- Update Patricia's Data ---
        patricia_user = db.query(models.User).filter(models.User.full_name == "Patricia Wannie").first()
        if patricia_user:
            print(f"🔄 Updating user: {patricia_user.full_name}")
            
            # Update Patricia's information
            patricia_user.id_no = "2024-00123"
            patricia_user.full_name = "Patricia Wannie"
            patricia_user.role = "student"  # Changed to lowercase
            patricia_user.department = "Computer Science"
            patricia_user.folder_name = "Patricia"
            patricia_user.image_path = "/database/Patricia/patricia.jpg"
            
            print("✅ Patricia's data updated successfully")
            print(f"   - ID: {patricia_user.id_no}")
            print(f"   - Name: {patricia_user.full_name}")
            print(f"   - Role: {patricia_user.role}")
            print(f"   - Department: {patricia_user.department}")
            print(f"   - Folder: {patricia_user.folder_name}")
            print(f"   - Image: {patricia_user.image_path}")
        else:
            print("❌ Patricia Wannie not found in database")

        # --- Add more users if needed ---
        # You can add more users here following the same pattern

        # Commit the changes to the database
        db.commit()
        print("\n🎉 Database update completed successfully!")

    except Exception as e:
        print(f"❌ An error occurred: {e}")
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
        print("-" * 60)
        
        users = db.query(models.User).all()
        if users:
            for user in users:
                print(f"👤 {user.full_name}")
                print(f"   ID: {user.id_no}")
                print(f"   Role: {user.role}")
                print(f"   Department: {user.department}")
                print(f"   Folder: {user.folder_name}")
                print(f"   Image: {user.image_path}")
                print()
        else:
            print("No users found in database.")
            
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 USER DATABASE UPDATE TOOL")
    print("=" * 50)
    
    # Show current users before update
    show_current_users()
    
    # Update the database
    update_users()
    
    # Show updated users
    show_current_users()
