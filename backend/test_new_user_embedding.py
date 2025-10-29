"""
Test if new user (drake malone) embedding can be created
"""
import os
from PIL import Image

print("="*60)
print("TESTING NEW USER EMBEDDING CREATION")
print("="*60)

# Check if drake malone image exists
drake_image_path = "database/drake malone/drake malone.jpg"

if not os.path.exists(drake_image_path):
    print(f"ERROR: Image not found at {drake_image_path}")
    exit(1)

print(f"\n1. Image found: {drake_image_path}")

# Check image can be opened
try:
    image = Image.open(drake_image_path).convert('RGB')
    print(f"2. Image opened successfully")
    print(f"   Size: {image.size}")
    print(f"   Mode: {image.mode}")
except Exception as e:
    print(f"ERROR opening image: {e}")
    exit(1)

print("\n" + "="*60)
print("Image is valid and can be processed!")
print("="*60)

print("\nNow checking what the face recognition system sees...")
print("Loading face recognition system...")

try:
    from Project import FaceRecognitionSystem
    
    face_system = FaceRecognitionSystem()
    print("✓ Face system initialized")
    
    print("\nBuilding database from 'database' folder...")
    face_system.build_database('database')
    
    print("\n" + "="*60)
    print("LOADED FACE EMBEDDINGS:")
    print("="*60)
    
    if face_system.known_face_embeddings:
        for name, embedding in face_system.known_face_embeddings.items():
            norm = embedding.norm().item()
            print(f"  - {name}: norm = {norm:.3f}")
        
        print(f"\nTotal users loaded: {len(face_system.known_face_embeddings)}")
        
        if "drake malone" in face_system.known_face_embeddings:
            print("\n✅ SUCCESS: drake malone embedding was created!")
        else:
            print("\n❌ PROBLEM: drake malone NOT in embeddings!")
            print(f"   Available: {list(face_system.known_face_embeddings.keys())}")
    else:
        print("\n❌ ERROR: No embeddings loaded at all!")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("TEST COMPLETE")
print("="*60)

