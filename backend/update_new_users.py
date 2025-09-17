#!/usr/bin/env python3
"""
Update Users Database Script
Updates Patricia's data and adds new users
"""

from sqlalchemy.orm import Session
import models
from database import SessionLocal

def update_new_users():
    """
    Update user data in the database:
    1. Update Patricia's information with new data
    2. Add new users: Nino, Ezekiel, Armandy
    """
    db = SessionLocal()

    try:
        print("🔄 Updating user database with new data...")

        # --- Update Patricia's Data ---
        patricia_user = db.query(models.User).filter(models.User.full_name == "Patricia Wannie").first()
        if patricia_user:
            print(f"🔄 Updating user: {patricia_user.full_name}")
            
            # Update Patricia's information with new data
            patricia_user.id_no = "221000019766"
            patricia_user.full_name = "Patricia Wannie Perez"
            patricia_user.role = models.RoleEnum.student
            patricia_user.department = "Computer Science Program"
            patricia_user.folder_name = "Patricia Wannie Perez"
            patricia_user.image_path = "/database/Patricia Wannie Perez/Patricia Wannie Perez.jpg"
            
            print("✅ Patricia's data updated successfully")
            print(f"   - ID: {patricia_user.id_no}")
            print(f"   - Name: {patricia_user.full_name}")
            print(f"   - Role: {patricia_user.role.value}")
            print(f"   - Department: {patricia_user.department}")
            print(f"   - Folder: {patricia_user.folder_name}")
            print(f"   - Image: {patricia_user.image_path}")
        else:
            print("❌ Patricia Wannie not found in database")

        # --- Add Nino Lucido ---
        existing_nino = db.query(models.User).filter(models.User.id_no == "211000019756").first()
        if not existing_nino:
            nino = models.User(
                id_no="211000019756",
                full_name="Nino Lucido",
                role=models.RoleEnum.student,
                department="Accountancy Program",
                folder_name="Nino Lucido",
                image_path="/database/Nino Lucido/Nino Lucido.jpg"
            )
            db.add(nino)
            print(f"✅ Added user: {nino.full_name}")
        else:
            print(f"ℹ️  User 'Nino Lucido' already exists. Skipping.")

        # --- Add Ezekiel Cuenca ---
        existing_ezekiel = db.query(models.User).filter(models.User.id_no == "121020019756").first()
        if not existing_ezekiel:
            ezekiel = models.User(
                id_no="121020019756",
                full_name="Ezekiel Cuenca",
                role=models.RoleEnum.staff,
                department="Teachers Education Program",
                folder_name="Ezekiel Cuenca",
                image_path="/database/Ezekiel Cuenca/Ezekiel Cuenca.jpg"
            )
            db.add(ezekiel)
            print(f"✅ Added user: {ezekiel.full_name}")
        else:
            print(f"ℹ️  User 'Ezekiel Cuenca' already exists. Skipping.")

        # --- Add Armandy Bollozos ---
        existing_armandy = db.query(models.User).filter(models.User.id_no == "211000029652").first()
        if not existing_armandy:
            armandy = models.User(
                id_no="211000029652",
                full_name="Armandy Bollozos",
                role=models.RoleEnum.staff,
                department="Accountancy Department",
                folder_name="Armandy Bollozos",
                image_path="/database/Armandy Bollozos/Armandy Bollozos.jpg"
            )
            db.add(armandy)
            print(f"✅ Added user: {armandy.full_name}")
        else:
            print(f"ℹ️  User 'Armandy Bollozos' already exists. Skipping.")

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
        print("-" * 80)
        
        users = db.query(models.User).all()
        if users:
            for i, user in enumerate(users, 1):
                print(f"👤 {i}. {user.full_name}")
                print(f"   ID: {user.id_no}")
                print(f"   Role: {user.role.value}")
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
    print("🚀 NEW USERS DATABASE UPDATE TOOL")
    print("=" * 60)
    
    # Show current users before update
    show_current_users()
    
    # Update the database
    update_new_users()
    
    # Show updated users
    show_current_users()
