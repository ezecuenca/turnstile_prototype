# FILE: backend/seed_database.py

from sqlalchemy.orm import Session
import models
import auth
from database import SessionLocal, engine


def seed_data():
    """
    This function adds current user data to the 'users' table.
    It checks if the users already exist to prevent duplicates.
    """
    # Create a new database session
    db = SessionLocal()

    try:
        print("🚀 SEEDING DATABASE WITH CURRENT USER DATA")
        print("=" * 60)

        # Current user data with RFID UIDs
        users_data = [
            {
                "id_no": "221000019766",
                "full_name": "Patricia Wannie Perez",
                "role": models.RoleEnum.student,
                "department": "Computer Science Program",
                "folder_name": "Patricia Wannie Perez",
                "image_path": "/database/Patricia Wannie Perez/Patricia Wannie Perez.jpg",
                "rfid_uid": "9F122DFC"  # Card 1 from our tests
            },
            {
                "id_no": "211000019756",
                "full_name": "Nino Lucido",
                "role": models.RoleEnum.student,
                "department": "Accountancy Program",
                "folder_name": "Nino Lucido",
                "image_path": "/database/Nino Lucido/Nino Lucido.jpg",
                "rfid_uid": "BFC40EFC"  # Card 2 from our tests
            },
            {
                "id_no": "121020019756",
                "full_name": "Ezekiel Cuenca",
                "role": models.RoleEnum.staff,
                "department": "Teachers Education Program",
                "folder_name": "Ezekiel Cuenca",
                "image_path": "/database/Ezekiel Cuenca/Ezekiel Cuenca.jpg",
                "rfid_uid": "7FD61EFC"  # Card 3 from our tests
            },
            {
                "id_no": "211000029652",
                "full_name": "Armandy Bollozos",
                "role": models.RoleEnum.staff,
                "department": "Accountancy Department",
                "folder_name": "Armandy Bollozos",
                "image_path": "/database/Armandy Bollozos/Armandy Bollozos.jpg",
                "rfid_uid": "BFB630FC"  # Card 4 from our tests
            }
        ]

        # Add each user
        for user_data in users_data:
            existing_user = db.query(models.User).filter(models.User.id_no == user_data["id_no"]).first()

            if not existing_user:
                new_user = models.User(**user_data)
                db.add(new_user)
                print(f"✅ Added user: {user_data['full_name']} (ID: {user_data['id_no']})")
                print(f"   Role: {user_data['role'].value}")
                print(f"   Department: {user_data['department']}")
                print(f"   Image: {user_data['image_path']}")
                print(f"   RFID UID: {user_data['rfid_uid']}")
                print()
            else:
                # Update existing user with RFID UID if not set
                if not existing_user.rfid_uid and user_data.get('rfid_uid'):
                    existing_user.rfid_uid = user_data['rfid_uid']
                    print(f"🔄 Updated RFID UID for: {existing_user.full_name} -> {user_data['rfid_uid']}")
                else:
                    print(f"⚠️  User '{existing_user.full_name}' (ID: {user_data['id_no']}) already exists. Skipping.")

        # Commit the changes to the database
        db.commit()
        print("🎉 Current user data has been added successfully!")
        
        # Display final count
        total_users = db.query(models.User).count()
        print(f"📊 Total users in database: {total_users}")

    except Exception as e:
        print(f"❌ An error occurred: {e}")
        # Roll back the changes in case of an error
        db.rollback()
    finally:
        # Always close the session
        db.close()
        print("🔒 Database session closed.")


def seed_admin():
    """
    This function adds the default admin user to the 'admins' table.
    """
    db = SessionLocal()

    # --- ADMIN CREDENTIALS ---
    ADMIN_USERNAME = "admin"
    ADMIN_EMAIL = "admin@fsuu.edu.ph"
    ADMIN_PASSWORD = "password123"
    # -------------------------

    try:
        print("\n🔐 SEEDING ADMIN USER")
        print("=" * 40)

        # Check if admin already exists
        existing_admin = db.query(models.Admin).filter(models.Admin.username == ADMIN_USERNAME).first()

        if existing_admin:
            print(f"⚠️  Admin user '{ADMIN_USERNAME}' already exists. Skipping.")
            return

        print(f"➕ Creating admin user '{ADMIN_USERNAME}'...")

        # Hash the password
        hashed_password = auth.get_password_hash(ADMIN_PASSWORD)

        # Create the new admin object
        new_admin = models.Admin(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            hashed_password=hashed_password
        )

        db.add(new_admin)
        db.commit()

        print(f"✅ Admin user '{ADMIN_USERNAME}' created successfully!")
        print("🔑 Login credentials:")
        print(f"   Username: {ADMIN_USERNAME}")
        print(f"   Password: {ADMIN_PASSWORD}")

    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()
        print("🔒 Admin session closed.")


if __name__ == "__main__":
    # This makes the script runnable from the command line
    seed_data()
    seed_admin()