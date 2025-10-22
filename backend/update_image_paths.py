"""
Update image paths in the database to use the correct format with leading slash
This script fixes image paths for users registered before the path format fix
"""

from sqlalchemy.orm import Session
import models
from database import SessionLocal
import os

def update_image_paths():
    """Update all user image paths to have correct format"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("UPDATING USER IMAGE PATHS")
        print("=" * 60)
        
        # Get all users
        users = db.query(models.User).all()
        print(f"\nFound {len(users)} users in database")
        
        updated_count = 0
        
        for user in users:
            old_path = user.image_path
            
            if not old_path:
                print(f"\n{user.full_name}: No image path (skipping)")
                continue
            
            # Check if path needs updating
            needs_update = False
            new_path = old_path
            
            # If path doesn't start with /, add it
            if old_path.startswith('static/images/'):
                new_path = f"/{old_path}"
                needs_update = True
            elif not old_path.startswith('/'):
                # Try to construct proper path from filename
                filename = os.path.basename(old_path)
                new_path = f"/static/images/{filename}"
                needs_update = True
            
            if needs_update:
                print(f"\n{user.full_name}:")
                print(f"  Old: {old_path}")
                print(f"  New: {new_path}")
                
                # Check if the actual file exists
                file_path = new_path.lstrip('/')  # Remove leading / for file system check
                if os.path.exists(file_path):
                    print(f"  ✅ File exists at: {file_path}")
                else:
                    print(f"  ⚠️  File not found at: {file_path}")
                    # Try to find the image in the user's database folder
                    if user.folder_name:
                        db_folder = f"database/{user.folder_name}"
                        if os.path.exists(db_folder):
                            files = os.listdir(db_folder)
                            image_files = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                            if image_files:
                                print(f"  Found image in database folder: {image_files[0]}")
                                # Copy to static/images
                                src = f"{db_folder}/{image_files[0]}"
                                filename = f"{user.full_name.replace(' ', '_')}.jpg"
                                dst = f"static/images/{filename}"
                                os.makedirs("static/images", exist_ok=True)
                                import shutil
                                shutil.copy(src, dst)
                                new_path = f"/static/images/{filename}"
                                print(f"  ✅ Copied to: {dst}")
                
                user.image_path = new_path
                updated_count += 1
            else:
                print(f"\n{user.full_name}: Path already correct ({old_path})")
        
        if updated_count > 0:
            db.commit()
            print(f"\n{'=' * 60}")
            print(f"✅ Updated {updated_count} user image paths!")
            print(f"{'=' * 60}")
        else:
            print(f"\n{'=' * 60}")
            print("✅ All image paths are already correct!")
            print(f"{'=' * 60}")
        
        # Show final results
        print(f"\nFinal image paths:")
        for user in db.query(models.User).all():
            print(f"  {user.full_name}: {user.image_path}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    update_image_paths()

