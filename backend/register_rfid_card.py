"""
RFID Card Registration Tool

This script helps you easily register RFID cards to users in your database.

Usage:
1. Run the script: python register_rfid_card.py
2. Scan an RFID card on the Arduino reader (or enter UID manually)
3. Enter the user's ID number
4. Card is registered to that user!

Author: Face Recognition Attendance System
"""

from database import SessionLocal
import models
import sys

def register_rfid_manual():
    """Register RFID card by manually entering UID and user ID"""
    db = SessionLocal()
    
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║          RFID Card Registration Tool                    ║")
    print("╚══════════════════════════════════════════════════════════╝\n")
    
    try:
        # Get RFID UID
        print("Step 1: Get RFID Card UID")
        print("─────────────────────────────────────────────────────")
        print("Options:")
        print("  a) Scan card (Arduino Serial Monitor shows: RFID:A1B2C3D4)")
        print("  b) Enter UID manually\n")
        
        rfid_uid = input("Enter RFID Card UID (e.g., A1B2C3D4E5F6): ").strip().upper()
        
        if not rfid_uid:
            print("❌ RFID UID cannot be empty!")
            return
        
        # Check if RFID already registered
        existing_user = db.query(models.User).filter(
            models.User.rfid_uid == rfid_uid
        ).first()
        
        if existing_user:
            print(f"\n⚠️  Warning: This RFID card is already registered to:")
            print(f"   Name: {existing_user.full_name}")
            print(f"   ID: {existing_user.id_no}")
            
            overwrite = input("\nDo you want to overwrite? (yes/no): ").strip().lower()
            if overwrite != 'yes':
                print("❌ Registration cancelled")
                return
            
            # Clear old assignment
            existing_user.rfid_uid = None
            db.commit()
            print("✅ Old assignment cleared")
        
        # Get user ID
        print("\nStep 2: Select User")
        print("─────────────────────────────────────────────────────")
        
        user_id_no = input("Enter User ID Number (e.g., 2021-123456): ").strip()
        
        if not user_id_no:
            print("❌ User ID cannot be empty!")
            return
        
        # Find user
        user = db.query(models.User).filter(
            models.User.id_no == user_id_no
        ).first()
        
        if not user:
            print(f"\n❌ Error: User with ID '{user_id_no}' not found in database!")
            print("\nAvailable users:")
            list_users(db)
            return
        
        # Confirm registration
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║              Confirm Registration                        ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print(f"\nRFID Card UID: {rfid_uid}")
        print(f"User Name:     {user.full_name}")
        print(f"User ID:       {user.id_no}")
        print(f"Role:          {user.role.value.title()}")
        print(f"Department:    {user.department.name if user.department else 'Unknown'}")
        
        confirm = input("\nRegister this card? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            user.rfid_uid = rfid_uid
            db.commit()
            
            print("\n✅ SUCCESS! RFID card registered successfully!")
            print(f"   {user.full_name} can now use card {rfid_uid}")
            print(f"   for attendance scanning.\n")
        else:
            print("\n❌ Registration cancelled")
    
    except KeyboardInterrupt:
        print("\n\n❌ Registration cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def list_users(db):
    """List all users in database"""
    users = db.query(models.User).all()
    
    if not users:
        print("No users found in database!")
        return
    
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║                    Users in Database                     ║")
    print("╚══════════════════════════════════════════════════════════╝\n")
    
    for user in users[:10]:  # Show first 10 users
        rfid_status = f"RFID: {user.rfid_uid}" if user.rfid_uid else "No RFID"
        print(f"  • {user.full_name}")
        print(f"    ID: {user.id_no} | {user.role.value.title()} | {rfid_status}")
    
    if len(users) > 10:
        print(f"\n  ... and {len(users) - 10} more users")
    
    print()

def view_registered_cards():
    """View all registered RFID cards"""
    db = SessionLocal()
    
    try:
        users_with_rfid = db.query(models.User).filter(
            models.User.rfid_uid.isnot(None)
        ).all()
        
        if not users_with_rfid:
            print("\n❌ No RFID cards registered yet!")
            return
        
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║              Registered RFID Cards                       ║")
        print("╚══════════════════════════════════════════════════════════╝\n")
        
        for user in users_with_rfid:
            print(f"  📇 {user.rfid_uid}")
            print(f"     → {user.full_name} ({user.id_no})")
            print(f"       {user.role.value.title()} - {user.department.name if user.department else 'Unknown'}")
            print()
        
        print(f"Total: {len(users_with_rfid)} cards registered\n")
    
    finally:
        db.close()

def remove_rfid_registration():
    """Remove RFID registration from a user"""
    db = SessionLocal()
    
    try:
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║          Remove RFID Card Registration                   ║")
        print("╚══════════════════════════════════════════════════════════╝\n")
        
        user_id_no = input("Enter User ID Number: ").strip()
        
        if not user_id_no:
            print("❌ User ID cannot be empty!")
            return
        
        user = db.query(models.User).filter(
            models.User.id_no == user_id_no
        ).first()
        
        if not user:
            print(f"❌ User with ID '{user_id_no}' not found!")
            return
        
        if not user.rfid_uid:
            print(f"⚠️  {user.full_name} doesn't have an RFID card registered.")
            return
        
        print(f"\nUser: {user.full_name}")
        print(f"Current RFID: {user.rfid_uid}")
        
        confirm = input("\nRemove this RFID registration? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            old_rfid = user.rfid_uid
            user.rfid_uid = None
            db.commit()
            print(f"\n✅ RFID card {old_rfid} unregistered from {user.full_name}")
        else:
            print("\n❌ Operation cancelled")
    
    finally:
        db.close()

def main_menu():
    """Show main menu"""
    while True:
        print("\n╔══════════════════════════════════════════════════════════╗")
        print("║          RFID Card Management                            ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print("\nOptions:")
        print("  1. Register new RFID card")
        print("  2. View registered cards")
        print("  3. Remove RFID registration")
        print("  4. List all users")
        print("  5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            register_rfid_manual()
        elif choice == '2':
            view_registered_cards()
        elif choice == '3':
            remove_rfid_registration()
        elif choice == '4':
            db = SessionLocal()
            list_users(db)
            db.close()
        elif choice == '5':
            print("\n👋 Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice! Please enter 1-5.")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  RFID Card Registration Tool")
    print("  Face Recognition Attendance System")
    print("="*60)
    
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
        sys.exit(0)

