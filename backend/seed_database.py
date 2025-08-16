# FILE: backend/seed_database.py

from sqlalchemy.orm import Session
import models
from database import SessionLocal, engine


def seed_data():
    """
    This function adds initial sample data to the 'users' table.
    It checks if the users already exist to prevent duplicates.
    """
    # Create a new database session
    db = SessionLocal()

    try:
        print("Seeding database with sample user data...")

        # --- Sample User 1: Patricia (Student) ---
        user1_id_no = "2024-00123"
        existing_user1 = db.query(models.User).filter(models.User.id_no == user1_id_no).first()

        if not existing_user1:
            patricia = models.User(
                id_no="2024-00123",
                full_name="Patricia Wannie",
                role="Student",
                department="Computer Studies Program",
                folder_name="Patricia",
                image_path="/static/images/patricia.jpg"
            )
            db.add(patricia)
            print(f"- Added user: {patricia.full_name}")
        else:
            print(f"- User '{existing_user1.full_name}' already exists. Skipping.")

        # --- Sample User 2: Anne Hathaway (Staff) ---
        user2_id_no = "2024-00789"
        existing_user2 = db.query(models.User).filter(models.User.id_no == user2_id_no).first()

        if not existing_user2:
            anne = models.User(
                id_no="2024-00789",
                full_name="Anne Hathaway",
                role="Staff",
                department="Arts and Science Program",
                folder_name="Anne Hathaway",
                image_path="/static/images/anne.jpg"
            )
            db.add(anne)
            print(f"- Added user: {anne.full_name}")
        else:
            print(f"- User '{existing_user2.full_name}' already exists. Skipping.")

        # --- Add more users here if you want ---

        # Commit the changes to the database
        db.commit()
        print("Sample data has been added successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")
        # Roll back the changes in case of an error
        db.rollback()
    finally:
        # Always close the session
        db.close()
        print("Database session closed.")


if __name__ == "__main__":
    # This makes the script runnable from the command line
    seed_data()