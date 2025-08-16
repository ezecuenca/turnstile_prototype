# FILE: backend/main.py (DEFINITIVE VERSION WITH SIMPLE, CUMULATIVE COUNTS)

import asyncio
import cv2
import time
import threading
from fastapi import FastAPI, WebSocket, Request, Depends
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timedelta  # <--- ADD timedelta HERE
import traceback
import io
import csv

# === ADD THESE IMPORTS FOR LOGIN FUNCTIONALITY ===
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
import schemas
import auth
# =================================================

import models
from database import SessionLocal, engine
from Project import FaceRecognitionSystem

# --- Database and App Initialization ---
models.Base.metadata.create_all(bind=engine)
app = FastAPI()

# --- Global Shutdown Event ---
shutdown_event = threading.Event()


@app.on_event("startup")
async def startup_event():
    print("Application startup...")


@app.on_event("shutdown")
def shutdown_event_handler():
    print("Application shutdown: Signaling background threads to exit...")
    shutdown_event.set()


# --- CORS, Static Files, Templates, DB Dependency (No changes) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- AI Model Initialization ---
print("Initializing Face Recognition System...")
face_system = FaceRecognitionSystem()
face_system.build_database('database')
print("System Initialized.")


# --- Routes (No changes) ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/export/csv")
def export_logs_as_csv(db: Session = Depends(get_db)):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Log ID", "Full Name", "Role", "Date", "Time In", "Time Out"])
    logs = db.query(models.AttendanceLog).order_by(models.AttendanceLog.time_in.desc()).all()
    for log in logs:
        if log.user: writer.writerow(
            [log.id, log.user.full_name, log.user.role.value, log.log_date.strftime("%Y-%m-%d"),
             log.time_in.strftime("%I:%M:%S %p"), log.time_out.strftime("%I:%M:%S %p") if log.time_out else "N/A"])
    stream.seek(0)
    headers = {"Content-Disposition": f"attachment; filename=attendance_log_{date.today().strftime('%Y-%m-%d')}.csv"}
    return StreamingResponse(stream, headers=headers, media_type="text/csv")


# ========================================================================
# === NEW CODE ADDED HERE FOR LOGIN, YOUR EXISTING CODE IS UNCHANGED ===
# ========================================================================
@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Find the admin by username
    admin = db.query(models.Admin).filter(models.Admin.username == form_data.username).first()

    # Check if admin exists and the password is correct
    if not admin or not auth.verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # If successful, create and return a JWT access token
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": admin.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


# ========================================================================


# --- Real-Time Recognition Logic ---
def recognition_thread_worker(loop: asyncio.AbstractEventLoop, websocket: WebSocket, db: Session,
                              distance_threshold: float):
    asyncio.set_event_loop(loop)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened(): print("THREAD ERROR: Could not open video stream."); return

    print("THREAD INFO: Camera opened. Starting recognition loop.")
    last_scan_times = {}
    COOLDOWN_SECONDS = 5

    while not shutdown_event.is_set() and websocket.client_state.name == 'CONNECTED':
        ret, frame = cap.read()
        if not ret: time.sleep(0.1); continue

        latest_scan_data = None
        try:
            # Face detection and matching logic remains the same
            results = face_system.detector(frame, verbose=False, imgsz=320)
            frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            best_match_name, min_distance = None, float('inf')
            for detection in results[0].boxes.data.tolist():
                x1, y1, x2, y2, _, _ = detection
                face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
                current_embedding = face_system.get_embedding(face_image)
                if current_embedding is not None:
                    for name, known_embedding in face_system.known_face_embeddings.items():
                        dist = (current_embedding - known_embedding).norm().item()
                        if dist < min_distance: min_distance, best_match_name = dist, name

            if best_match_name and min_distance < distance_threshold:
                user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                if user:
                    current_time = datetime.now()
                    last_scan = last_scan_times.get(user.id)
                    if not last_scan or (current_time - last_scan).total_seconds() > COOLDOWN_SECONDS:
                        last_scan_times[user.id] = current_time
                        today = date.today()
                        open_log = db.query(models.AttendanceLog).filter(models.AttendanceLog.user_id == user.id,
                                                                         models.AttendanceLog.log_date == today,
                                                                         models.AttendanceLog.time_out.is_(
                                                                             None)).first()
                        if open_log:
                            open_log.time_out = current_time;
                            db.commit();
                            status_message = "Time Out";
                            log_time = open_log.time_out.strftime("%I:%M:%S %p")
                        else:
                            new_log = models.AttendanceLog(user_id=user.id, time_in=current_time);
                            db.add(new_log);
                            db.commit();
                            status_message = "Time In";
                            log_time = new_log.time_in.strftime("%I:%M:%S %p")

                        # ==========================================================
                        # === ONLY CHANGE IS HERE: ADDED "id_no": user.id_no,   ===
                        # ==========================================================
                        latest_scan_data = {
                            "full_name": user.full_name,
                            "id_no": user.id_no,
                            "image_path": user.image_path,
                            "role": user.role.value,
                            "department": user.department,
                            "status": status_message,
                            "log_time": log_time
                        }

            # --- FINAL, SIMPLIFIED ANALYTICS LOGIC ---
            today = date.today()

            # Stat 1: Total number of 'Time In' events today.
            total_entries_today = db.query(models.AttendanceLog).filter(models.AttendanceLog.log_date == today).count()

            # Stat 2: Total number of 'Time In' events for Students.
            student_entries_today = db.query(models.AttendanceLog).join(models.User).filter(
                models.AttendanceLog.log_date == today,
                models.User.role == 'Student'
            ).count()

            # Stat 3: Total number of 'Time In' events for Staff.
            staff_entries_today = db.query(models.AttendanceLog).join(models.User).filter(
                models.AttendanceLog.log_date == today,
                models.User.role == 'Staff'
            ).count()

            payload = {
                "stats": {
                    "total_entries": total_entries_today,
                    "students_entered": student_entries_today,
                    "staff_entered": staff_entries_today
                },
                "latest_scan": latest_scan_data
            }

            if not shutdown_event.is_set():
                asyncio.run_coroutine_threadsafe(websocket.send_json(payload), loop)
            time.sleep(0.1)
        except Exception as e:
            print(f"Error in recognition thread: {e}");
            break

    cap.release()
    print("THREAD INFO: Shutdown signaled. Camera released, thread finishing.")


# --- WebSocket Endpoint ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    await websocket.accept()
    print("Client connected via WebSocket.")
    loop = asyncio.get_running_loop()
    shutdown_event.clear()

    try:
        await loop.run_in_executor(None, recognition_thread_worker, loop, websocket, db, 1.2)
    except Exception as e:
        print(f"Websocket connection error: {e}")
    finally:
        print("Client disconnected. Cleaning up.")
        shutdown_event.set()