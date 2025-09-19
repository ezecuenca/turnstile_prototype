#!/usr/bin/env python3
"""
Database Setup Script for Face Recognition System
Creates the database and tables if they don't exist
"""

import pymysql
from sqlalchemy import create_engine, text
import os

def create_database():
    """Create the face_recognition database if it doesn't exist"""
    try:
        # Connect to MySQL server without specifying database
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='admin123',
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # Create database if it doesn't exist
            cursor.execute("CREATE DATABASE IF NOT EXISTS face_recognition")
            print("✅ Database 'face_recognition' created or already exists")
            
            # Use the database
            cursor.execute("USE face_recognition")
            print("✅ Connected to 'face_recognition' database")
            
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create all required tables using SQLAlchemy"""
    try:
        # Database connection string
        DATABASE_URL = "mysql+pymysql://root:admin123@localhost:3306/face_recognition"
        engine = create_engine(DATABASE_URL)
        
        # Import models to register them with Base
        from models import Base
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ All database tables created successfully")
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result]
            print(f"📋 Created tables: {', '.join(tables)}")
            
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def test_connection():
    """Test the database connection"""
    try:
        DATABASE_URL = "mysql+pymysql://root:admin123@localhost:3306/face_recognition"
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1 as test"))
            if result.fetchone()[0] == 1:
                print("✅ Database connection test successful")
                return True
                
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False
    
    return False

def main():
    """Main setup function"""
    print("🚀 Setting up Face Recognition Database")
    print("=" * 50)
    
    # Step 1: Create database
    print("\n📊 Step 1: Creating database...")
    if not create_database():
        print("❌ Failed to create database. Exiting.")
        return False
    
    # Step 2: Create tables
    print("\n📋 Step 2: Creating tables...")
    if not create_tables():
        print("❌ Failed to create tables. Exiting.")
        return False
    
    # Step 3: Test connection
    print("\n🔍 Step 3: Testing connection...")
    if not test_connection():
        print("❌ Connection test failed. Exiting.")
        return False
    
    print("\n🎉 Database setup completed successfully!")
    print("💡 You can now start your server with: python run_server.py")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Database setup failed. Please check the errors above.")
        exit(1)
    else:
        print("\n✅ Setup completed! Your database is ready.")
