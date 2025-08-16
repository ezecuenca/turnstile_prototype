# backend/create_tables.py
from database import engine, Base
import models

print("Connecting to the database and creating tables...")
Base.metadata.create_all(bind=engine)
print("Tables 'users' and 'attendance_logs' have been created successfully.")
print("You can now add data to the 'users' table.")