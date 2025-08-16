# backend/main.py

import sys
import os
import asyncio
import cv2
from fastapi import FastAPI, WebSocket, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware  # <-- IMPORT CORS
from PIL import Image
from sqlalchemy.orm import Session
from datetime import date, datetime

# --- Direct Imports ---
# Since all .py files are in the same 'backend' folder, we can import them directly.
import models
from database import SessionLocal, engine
from Project import FaceRecognitionSystem

# Create database tables if they don't exist
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- 1. ADD CORS MIDDLEWARE ---
# This is crucial for allowing your React app (running on localhost:3000)
# to communicate with your FastAPI backend (running on localhost:8000).
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Paths for Static Files and Templates ---
app.mount("/static", StaticFiles(directory="static"), name="static")
# This assumes your 'templates' folder for index.html is in the 'backend' folder.
# If it's outside, use Jinja2Templates(directory="../templates")
templates = Jinja2Templates(directory="templates")


# --- DATABASE DEPENDENCY ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- INITIALIZE THE FACE RECOGNITION SYSTEM ---
print("Initializing Face Recognition System...")
face_system = FaceRecognitionSystem()
# 'database' (for training images) is in the same directory as main.py
face_system.build_database('database')
print("System Initialized.")


# --- WEBSITE ENDPOINTS (Optional, good for testing) ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serves a basic HTML page, not directly used by React but good for testing."""
    return templates.TemplateResponse("index.html", {"request": request})


# --- 2. UPDATED WEBSOCKET ENDPOINT ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    """Handles the real-time face recognition and sends log updates to the React frontend."""
    await websocket.accept()
    print("Client connected via WebSocket. Starting face recognition...")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open video stream.")
        await websocket.close(code=1011, reason="Could not open camera.")
        return

    distance_threshold = 1.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame, exiting.")
                break

            # --- Face Detection and Recognition Loop ---
            results = face_system.detector(frame, verbose=False)  # verbose=False for cleaner logs
            frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            detected_user_folder = None
            min_dist_found = float('inf')

            for detection in results[0].boxes.data.tolist():
                x1, y1, x2, y2, _, _ = detection
                face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
                current_embedding = face_system._get_embedding(face_image)

                if current_embedding is not None:
                    # Compare with all known faces
                    for name, known_embedding in face_system.known_face_embeddings.items():
                        dist = (current_embedding - known_embedding).norm().item()
                        if dist < min_dist_found:
                            min_dist_found = dist
                            detected_user_folder = name if dist < distance_threshold else None

            # --- Database Logic and Data Sending ---
            latest_scan_data = None  # Holds the data for the most recently scanned person

            if detected_user_folder:
                user = db.query(models.User).filter(models.User.folder_name == detected_user_folder).first()

                if user:
                    today = date.today()
                    # Check for an existing log for this user today with NO time_out
                    log_entry = db.query(models.AttendanceLog).filter(
                        models.AttendanceLog.user_id == user.id,
                        models.AttendanceLog.log_date == today,
                        models.AttendanceLog.time_out == None
                    ).first()

                    if log_entry:
                        # This is a TIME-OUT scan
                        log_entry.time_out = datetime.now()
                        print(f"Logging TIME-OUT for {user.full_name}")
                    else:
                        # This is a new TIME-IN scan
                        log_entry = models.AttendanceLog(user_id=user.id)
                        db.add(log_entry)
                        print(f"Logging TIME-IN for {user.full_name}")

                    db.commit()

                    # Prepare the data for the recognized user
                    latest_scan_data = {
                        "id_no": user.id_no,
                        "full_name": user.full_name,
                        "image_path": user.image_path,  # e.g., "/static/images/user1.jpg"
                        "role": user.role.value,
                        "department": user.department,
                    }

                    # Cooldown period to prevent the same person from being scanned repeatedly
                    await asyncio.sleep(5)

            # --- ALWAYS calculate and send stats, even if no one was detected ---
            today = date.today()
            total_entries_query = db.query(models.AttendanceLog).filter(models.AttendanceLog.log_date == today)

            total_entries = total_entries_query.count()

            students_entered = total_entries_query.join(models.User).filter(
                models.User.role == 'Student'
            ).count()

            staff_entered = total_entries_query.join(models.User).filter(
                models.User.role == 'Staff'
            ).count()

            # Prepare the final JSON payload in the format the frontend expects
            payload = {
                "stats": {
                    "total_entries": total_entries,
                    "students_entered": students_entered,
                    "staff_entered": staff_entered,
                    "failed_scans": 0  # Placeholder: Implement logic for this if needed
                },
                "latest_scan": latest_scan_data  # This will be the user dict or null
            }

            # Send the complete payload to the frontend
            await websocket.send_json(payload)

            # --- Display the live feed on the server machine (for debugging) ---
            cv2.imshow('Live Scan - Press Q to Stop', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            # Brief pause to prevent the loop from running too fast
            await asyncio.sleep(0.01)

    except Exception as e:
        print(f"An error occurred in WebSocket connection: {e}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        await websocket.close()
        print("WebSocket connection closed, camera released.")

# --- To run the server ---
# Open a terminal in the 'backend' folder, activate venv, and run:
# uvicorn main:app --reload