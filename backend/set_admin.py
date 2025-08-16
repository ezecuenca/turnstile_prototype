# FILE: backend/set_admin.py

from database import SessionLocal
import models
import auth


def set_admin_user():
    db = SessionLocal()

    # --- DEFINE YOUR ADMIN CREDENTIALS HERE ---
    ADMIN_USERNAME = "admin"
    ADMIN_EMAIL = "admin@fsuu.edu.ph"
    ADMIN_PASSWORD = "password123"  # Change this to a secure password
    # -----------------------------------------

    try:
        # Check if the admin user already exists
        existing_admin = db.query(models.Admin).filter(models.Admin.username == ADMIN_USERNAME).first()

        if existing_admin:
            print(f"Admin user '{ADMIN_USERNAME}' already exists. Skipping.")
            return

        print(f"Creating default admin user '{ADMIN_USERNAME}'...")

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

        print(f"\n[SUCCESS] Admin user '{ADMIN_USERNAME}' was created successfully.")
        print("You can now log in with:")
        print(f"  Username: {ADMIN_USERNAME}")
        print(f"  Password: {ADMIN_PASSWORD}")

    except Exception as e:
        print(f"\n[ERROR] An error occurred: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    set_admin_user()