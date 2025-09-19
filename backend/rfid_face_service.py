#!/usr/bin/env python3
"""
Integrated RFID + Face Recognition Service
Combines RFID card scanning with face recognition for attendance
"""

import cv2
import time
import threading
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import logging

from rfid_scanner import RFIDScanner
from Project import FaceRecognitionSystem
from database import get_db
from models import User, AttendanceLog, FailureTypeEnum
from sqlalchemy.orm import Session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RFIDFaceService:
    """Integrated RFID + Face Recognition Service"""
    
    def __init__(self):
        self.face_system = FaceRecognitionSystem()
        self.rfid_scanner = RFIDScanner(on_card_detected=self.on_rfid_card_detected)
        
        self.is_active = False
        self.current_user = None
        self.camera = None
        self.face_recognition_active = False
        
        # Face recognition settings
        self.face_cooldown = 5.0  # 5 seconds between face recognition attempts
        self.last_face_recognition_time = 0
        
        # Build face database
        self.build_face_database()
    
    def build_face_database(self):
        """Build the face recognition database from stored images"""
        try:
            self.face_system.build_database("database")
            logger.info("✅ Face database built successfully")
        except Exception as e:
            logger.error(f"❌ Error building face database: {e}")
    
    def on_rfid_card_detected(self, rfid_uid: str):
        """Callback when RFID card is detected"""
        logger.info(f"🆔 RFID Card detected: {rfid_uid}")
        
        # Get user from database by RFID UID
        db = next(get_db())
        try:
            user = db.query(User).filter(User.rfid_uid == rfid_uid).first()
            
            if user:
                self.current_user = user
                logger.info(f"👤 User identified: {user.full_name} ({user.id_no})")
                
                # Start face recognition process
                self.start_face_recognition()
                
            else:
                logger.warning(f"⚠️ No user found for RFID UID: {rfid_uid}")
                self.current_user = None
                
        except Exception as e:
            logger.error(f"❌ Database error: {e}")
        finally:
            db.close()
    
    def start_face_recognition(self):
        """Start the face recognition process"""
        if not self.current_user:
            logger.error("❌ No current user for face recognition")
            return
        
        if self.face_recognition_active:
            logger.info("🔄 Face recognition already active")
            return
        
        # Initialize camera if not already done
        if not self.camera:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                logger.error("❌ Failed to open camera")
                return
        
        self.face_recognition_active = True
        logger.info(f"🎥 Starting face recognition for: {self.current_user.full_name}")
        
        # Start face recognition in a separate thread
        face_thread = threading.Thread(target=self.face_recognition_worker, daemon=True)
        face_thread.start()
    
    def face_recognition_worker(self):
        """Worker thread for face recognition"""
        try:
            while self.face_recognition_active and self.current_user:
                current_time = time.time()
                
                # Check cooldown
                if current_time - self.last_face_recognition_time < self.face_cooldown:
                    time.sleep(0.1)
                    continue
                
                # Capture frame
                ret, frame = self.camera.read()
                if not ret:
                    time.sleep(0.1)
                    continue
                
                # Detect faces
                results = self.face_system.detector(frame)
                
                if len(results) > 0:
                    # Get first face detection
                    result = results[0]
                    boxes = result.boxes
                    
                    if len(boxes) > 0:
                        box = boxes[0]
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        # Check for liveness (anti-spoofing)
                        is_live, liveness_reason = self.face_system.detect_liveness(frame, (x1, y1, x2, y2))
                        
                        if not is_live:
                            logger.warning(f"🚫 Spoofing detected: {liveness_reason}")
                            self.log_failed_scan("spoofing_detected", f"Photo/fake face detected - {liveness_reason}")
                            continue
                        
                        # Perform face recognition
                        self.perform_face_recognition(frame, (x1, y1, x2, y2))
                        
                time.sleep(0.1)
                
        except Exception as e:
            logger.error(f"❌ Error in face recognition worker: {e}")
        finally:
            self.face_recognition_active = False
            logger.info("🛑 Face recognition stopped")
    
    def perform_face_recognition(self, frame, face_bbox):
        """Perform face recognition on the detected face"""
        try:
            # Extract face region
            x1, y1, x2, y2 = face_bbox
            face_region = frame[int(y1):int(y2), int(x1):int(x2)]
            
            if face_region.size == 0:
                return
            
            # Convert to PIL Image for face recognition
            from PIL import Image
            import cv2
            face_pil = Image.fromarray(cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB))
            
            # Get face embedding
            face_embedding = self.face_system.get_embedding(face_pil)
            if face_embedding is None:
                return
            
            # Compare with known faces
            recognized_name = None
            min_distance = float('inf')
            
            for name, known_embedding in self.face_system.known_face_embeddings.items():
                distance = self.face_system.calculate_distance(face_embedding, known_embedding)
                if distance < min_distance:
                    min_distance = distance
                    recognized_name = name
            
            # Check if recognition is confident enough
            threshold = 1.0  # Adjust as needed
            if min_distance < threshold and recognized_name:
                # Verify the recognized face matches the current user
                if self.current_user.folder_name == recognized_name:
                    # SUCCESS: Face matches the RFID card
                    logger.info(f"✅ SUCCESS: {self.current_user.full_name} verified!")
                    self.log_successful_attendance()
                    self.stop_face_recognition()
                else:
                    # MISMATCH: Face doesn't match RFID card
                    logger.warning(f"❌ FACE MISMATCH: Expected {self.current_user.full_name}, got {recognized_name}")
                    self.log_failed_scan("face_mismatch", f"Face mismatch - ID used ({self.current_user.id_no})")
            else:
                # No face recognized
                logger.warning("❌ No face recognized")
                self.log_failed_scan("no_face_detected", "No recognizable face detected")
            
            self.last_face_recognition_time = time.time()
            
        except Exception as e:
            logger.error(f"❌ Error in face recognition: {e}")
    
    def log_successful_attendance(self):
        """Log successful attendance"""
        if not self.current_user:
            return
        
        db = next(get_db())
        try:
            # Check if already logged today
            today = datetime.now().date()
            existing_log = db.query(AttendanceLog).filter(
                AttendanceLog.user_id == self.current_user.id,
                AttendanceLog.date == today
            ).first()
            
            if existing_log:
                logger.info(f"⚠️ Attendance already logged today for {self.current_user.full_name}")
                return
            
            # Create attendance log
            attendance_log = AttendanceLog(
                user_id=self.current_user.id,
                date=today,
                time_in=datetime.now().time(),
                status="present"
            )
            
            db.add(attendance_log)
            db.commit()
            
            logger.info(f"📝 Attendance logged for {self.current_user.full_name}")
            
        except Exception as e:
            logger.error(f"❌ Error logging attendance: {e}")
            db.rollback()
        finally:
            db.close()
    
    def log_failed_scan(self, failure_type: str, failure_reason: str):
        """Log failed scan attempt"""
        db = next(get_db())
        try:
            from models import FailedScan
            
            failed_scan = FailedScan(
                scanned_id=self.current_user.id_no if self.current_user else "UNKNOWN",
                failure_type=FailureTypeEnum(failure_type),
                failure_reason=failure_reason,
                image_path=None,  # Could save captured image here
                timestamp=datetime.now()
            )
            
            db.add(failed_scan)
            db.commit()
            
            logger.info(f"📝 Failed scan logged: {failure_type} - {failure_reason}")
            
        except Exception as e:
            logger.error(f"❌ Error logging failed scan: {e}")
            db.rollback()
        finally:
            db.close()
    
    def stop_face_recognition(self):
        """Stop face recognition"""
        self.face_recognition_active = False
        self.current_user = None
        logger.info("🛑 Face recognition stopped")
    
    def start_service(self):
        """Start the integrated RFID + Face Recognition service"""
        if self.is_active:
            logger.warning("⚠️ Service is already active")
            return False
        
        logger.info("🚀 Starting RFID + Face Recognition Service")
        
        # Start RFID scanner
        if not self.rfid_scanner.start_scanning():
            logger.error("❌ Failed to start RFID scanner")
            return False
        
        self.is_active = True
        logger.info("✅ RFID + Face Recognition Service started")
        return True
    
    def stop_service(self):
        """Stop the integrated service"""
        if not self.is_active:
            logger.warning("⚠️ Service is not active")
            return False
        
        logger.info("🛑 Stopping RFID + Face Recognition Service")
        
        # Stop face recognition
        self.stop_face_recognition()
        
        # Stop RFID scanner
        self.rfid_scanner.stop_scanning()
        
        # Release camera
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.is_active = False
        logger.info("✅ Service stopped")
        return True
    
    def get_status(self) -> Dict[str, Any]:
        """Get service status"""
        rfid_status = self.rfid_scanner.get_status()
        
        return {
            "service_active": self.is_active,
            "face_recognition_active": self.face_recognition_active,
            "current_user": {
                "name": self.current_user.full_name if self.current_user else None,
                "id_no": self.current_user.id_no if self.current_user else None,
                "role": self.current_user.role.value if self.current_user else None
            } if self.current_user else None,
            "rfid_scanner": rfid_status,
            "camera_active": self.camera is not None and self.camera.isOpened()
        }

# Test function
def test_rfid_face_service():
    """Test the integrated RFID + Face Recognition service"""
    service = RFIDFaceService()
    
    try:
        print("🚀 Starting RFID + Face Recognition Service Test")
        print("📋 Place RFID cards on the reader to test...")
        print("Press Ctrl+C to stop")
        
        if service.start_service():
            while True:
                time.sleep(1)
                status = service.get_status()
                if status['current_user']:
                    print(f"👤 Current user: {status['current_user']['name']}")
        else:
            print("❌ Failed to start service")
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping service...")
        service.stop_service()
        print("✅ Test completed")

if __name__ == "__main__":
    test_rfid_face_service()
