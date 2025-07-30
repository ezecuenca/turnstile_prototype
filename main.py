import asyncio
import cv2
from datetime import datetime
from fastapi import FastAPI, WebSocket, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from PIL import Image

# Import your existing face recognition system
from Project import FaceRecognitionSystem

# --- 1. SETUP & DATA ---
STUDENT_DATA = {
    "Patricia": {
        "full_name": "Patricia Wannie",
        "id_no": "2024-00123",
        "image_path": "/static/images/patricia.jpg",
        "type": "student"
    },
    "Anne Hathaway": {
        "full_name": "Anne Hathaway",
        "id_no": "2024-00789",
        "image_path": "/static/images/anne.jpg",
        "type": "staff"  # You can mark some as staff
    }
}


# --- 2. ANALYTICS TRACKING ---
class AnalyticsTracker:
    def __init__(self):
        self.total_entries = 0
        self.students_entered = 0
        self.staff_entered = 0
        self.failed_scans = 0
        self.recognized_people = set()  # To avoid counting the same person multiple times in a session

    def add_recognition(self, person_name):
        """Add a successful recognition"""
        if person_name not in self.recognized_people:
            self.recognized_people.add(person_name)
            self.total_entries += 1

            person_data = STUDENT_DATA.get(person_name)
            if person_data:
                if person_data["type"] == "student":
                    self.students_entered += 1
                elif person_data["type"] == "staff":
                    self.staff_entered += 1

    def add_failed_scan(self):
        """Add a failed scan"""
        self.failed_scans += 1

    def get_stats(self):
        """Get current statistics"""
        return {
            "total_entries": self.total_entries,
            "students_entered": self.students_entered,
            "staff_entered": self.staff_entered,
            "failed_scans": self.failed_scans
        }

    def reset_stats(self):
        """Reset all statistics"""
        self.total_entries = 0
        self.students_entered = 0
        self.staff_entered = 0
        self.failed_scans = 0
        self.recognized_people.clear()


# Initialize analytics tracker
analytics = AnalyticsTracker()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

print("Initializing Face Recognition System...")
face_system = FaceRecognitionSystem()
face_system.build_database('database')
print("System Initialized.")


# --- 3. WEBSITE ENDPOINTS ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "Face Recognition Analytics"})


@app.get("/api/stats")
async def get_analytics():
    """API endpoint to get current analytics"""
    return analytics.get_stats()


@app.post("/api/reset-stats")
async def reset_analytics():
    """API endpoint to reset analytics"""
    analytics.reset_stats()
    return {"message": "Analytics reset successfully", "stats": analytics.get_stats()}


# --- 4. WEBSOCKET WITH DYNAMIC ANALYTICS ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Client connected. Starting face recognition...")

    # Send initial analytics when client connects
    await websocket.send_json({
        "type": "analytics_update",
        "data": analytics.get_stats()
    })

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open video stream.")
        await websocket.close(code=1011, reason="Could not open camera.")
        return

    distance_threshold = 1.0
    detection_cooldown = asyncio.Event()
    detection_cooldown.set()

    show_scan_failed_until = 0.0

    async def cooldown_timer():
        await asyncio.sleep(5)  # 5-second cooldown after a successful scan
        detection_cooldown.set()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if detection_cooldown.is_set():
                results = face_system.detector(frame)
                frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

                detected_person = None
                unknown_detected = False

                for detection in results[0].boxes.data.tolist():
                    x1, y1, x2, y2, _, _ = detection
                    face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
                    current_embedding = face_system._get_embedding(face_image)

                    if current_embedding is not None:
                        min_dist, identity = min(
                            ((current_embedding - known_embedding).norm().item(), name) for name, known_embedding in
                            face_system.known_face_embeddings.items())

                        if min_dist < distance_threshold:
                            detected_person = identity
                            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                            cv2.putText(frame, identity, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                                        (0, 255, 0), 2)
                        else:
                            unknown_detected = True
                            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)
                            cv2.putText(frame, "Unknown", (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                                        (0, 0, 255), 2)

                if detected_person:
                    print(f"Detected {detected_person}. Updating analytics and sending data.")
                    analytics.add_recognition(detected_person)
                    student_info = STUDENT_DATA.get(detected_person)
                    if student_info:
                        await websocket.send_json({"type": "recognition", "data": student_info})
                    else:
                        await websocket.send_json({"type": "unknown"})
                    await websocket.send_json({"type": "analytics_update", "data": analytics.get_stats()})
                    detection_cooldown.clear()
                    asyncio.create_task(cooldown_timer())

                elif unknown_detected:
                    print("Unknown person detected. Displaying message on webcam.")

                    # --- MODIFICATION: The line below is now removed ---
                    # analytics.add_failed_scan() # This no longer counts as a "failed scan" for the analytics card.

                    show_scan_failed_until = asyncio.get_event_loop().time() + 3.0

                    await websocket.send_json({"type": "unknown"})

                    # We still send the analytics update, but the failed_scans value will not have changed.
                    await websocket.send_json({"type": "analytics_update", "data": analytics.get_stats()})

                    detection_cooldown.clear()
                    asyncio.create_task(cooldown_timer())

            if asyncio.get_event_loop().time() < show_scan_failed_until:
                text1 = "SCAN FAILED"
                font1 = cv2.FONT_HERSHEY_SIMPLEX
                font_scale1 = 1.5
                thickness1 = 2

                text2 = "Please try again"
                font2 = cv2.FONT_HERSHEY_SIMPLEX
                font_scale2 = 1.0
                thickness2 = 2

                text_size1, _ = cv2.getTextSize(text1, font1, font_scale1, thickness1)
                text_size2, _ = cv2.getTextSize(text2, font2, font_scale2, thickness2)

                frame_width = frame.shape[1]
                text1_x = (frame_width - text_size1[0]) // 2
                text1_y = 50

                text2_x = (frame_width - text_size2[0]) // 2
                text2_y = text1_y + text_size1[1] + 15

                max_text_width = max(text_size1[0], text_size2[0])
                rect_x1 = (frame_width - max_text_width) // 2 - 15
                rect_y1 = text1_y - text_size1[1] - 10
                rect_x2 = rect_x1 + max_text_width + 30
                rect_y2 = text2_y + 15

                cv2.rectangle(frame, (rect_x1, rect_y1), (rect_x2, rect_y2), (0, 0, 255), -1)
                cv2.putText(frame, text1, (text1_x, text1_y), font1, font_scale1, (255, 255, 255), thickness1)
                cv2.putText(frame, text2, (text2_x, text2_y), font2, font_scale2, (255, 255, 255), thickness2)

            cv2.imshow('Live Scan - Press Q in this window to Stop', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            await asyncio.sleep(0.01)

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        await websocket.close()
        print("Connection closed, camera released.")


# --- 5. ADDITIONAL UTILITY ENDPOINTS ---

@app.get("/api/recognized-people")
async def get_recognized_people():
    """Get list of people recognized in current session"""
    return {"recognized_people": list(analytics.recognized_people)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)