#!/usr/bin/env python3
"""
Add RFID UID column to users table
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine
from sqlalchemy import text

def add_rfid_column():
    """Add rfid_uid column to users table"""
    try:
        with engine.connect() as connection:
            # Check if column already exists
            result = connection.execute(text("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = 'users' AND COLUMN_NAME = 'rfid_uid'
            """))
            
            if result.fetchone():
                print("✅ RFID UID column already exists")
                return True
            
            # Add the column
            connection.execute(text("""
                ALTER TABLE users 
                ADD COLUMN rfid_uid VARCHAR(20) UNIQUE
            """))
            
            connection.commit()
            print("✅ Successfully added rfid_uid column to users table")
            return True
            
    except Exception as e:
        print(f"❌ Error adding RFID column: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Adding RFID UID column to users table...")
    add_rfid_column()
