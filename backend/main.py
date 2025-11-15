# FILE: backend/main.py

import asyncio
import cv2
import time
import threading
import logging
import schedule
import shutil
from fastapi import FastAPI, WebSocket, Request, Depends
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
import io
import csv
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from fastapi import File, UploadFile, Form, Body
import numpy as np

from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
import schemas
import auth

import models
from database import SessionLocal, engine
from Project import FaceRecognitionSystem
from image_utils import ImageJSONConverter
from rfid_scanner import RFIDScanner

# --- Retention Configuration ---
RETENTION_CONFIG_FILE = "retention_config.txt"

# --- Failed Recognition Cooldown ---
# Track last failed recognition time to prevent spam
last_failed_recognition_time = {}
FAILED_RECOGNITION_COOLDOWN = 5  # seconds

def get_retention_days():
    """Get retention period from config file, default to 30 days"""
    try:
        if os.path.exists(RETENTION_CONFIG_FILE):
            with open(RETENTION_CONFIG_FILE, 'r') as f:
                days = int(f.read().strip())
                return max(1, days)  # Minimum 1 day
    except:
        pass
    return 30  # Default to 30 days

def set_retention_days(days):
    """Set retention period in config file"""
    try:
        days = max(1, int(days))  # Minimum 1 day
        with open(RETENTION_CONFIG_FILE, 'w') as f:
            f.write(str(days))
        return days
    except:
        return None

# --- Automated Cleanup Task for Configurable Retention ---
def automated_cleanup_task():
    """Automated task to clean up logs older than configured retention period"""
    try:
        db = SessionLocal()
        retention_days = get_retention_days()
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        # Count logs to be deleted
        old_attendance_logs = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.time_in < cutoff_date
        ).count()
        
        old_failed_scans = db.query(models.FailedScan).filter(
            models.FailedScan.timestamp < cutoff_date
        ).count()
        
        if old_attendance_logs > 0 or old_failed_scans > 0:
            # Delete old attendance logs
            db.query(models.AttendanceLog).filter(
                models.AttendanceLog.time_in < cutoff_date
            ).delete()
            
            # Delete old failed scans
            db.query(models.FailedScan).filter(
                models.FailedScan.timestamp < cutoff_date
            ).delete()
            
            db.commit()
            logger.info(f"🔄 Automated cleanup: Deleted {old_attendance_logs} attendance logs and {old_failed_scans} failed scans older than {retention_days} days")
        else:
            logger.info(f"🔄 Automated cleanup: No logs older than {retention_days} days found")
            
    except Exception as e:
        logger.error(f"❌ Error in automated cleanup task: {e}")
        if 'db' in locals():
            db.rollback()
    finally:
        if 'db' in locals():
            db.close()

def run_scheduler():
    """Run the scheduler in a separate thread"""
    # Schedule cleanup to run daily at 2:00 AM
    schedule.every().day.at("02:00").do(automated_cleanup_task)
    
    logger.info("📅 Automated cleanup scheduled: Daily at 2:00 AM")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

# Start the scheduler in a background thread
scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
scheduler_thread.start()

# --- Helper function to get failure type ID ---
def get_failure_type_id(db: Session, failure_type_name: str):
    """Get failure type ID by name, create if doesn't exist"""
    failure_type = db.query(models.FailureType).filter(models.FailureType.name == failure_type_name).first()
    if not failure_type:
        # Create new failure type if it doesn't exist
        failure_type = models.FailureType(name=failure_type_name)
        db.add(failure_type)
        db.commit()
    return failure_type.id

# --- Helper function to log failed scans ---
def log_failed_scan(db: Session, scanned_id: str, failure_type: str, failure_reason: str, image_path: str = None):
    """Log a failed scan attempt to the database"""
    try:
        failure_type_id = get_failure_type_id(db, failure_type)
        failed_scan = models.FailedScan(
            scanned_id=scanned_id,
            failure_type_id=failure_type_id,
            failure_reason=failure_reason,
            image_path=image_path
        )
        db.add(failed_scan)
        db.commit()
        print(f"📝 Logged failed scan: {failure_type} - {failure_reason}")
    except Exception as e:
        print(f"❌ Error logging failed scan: {e}")
        db.rollback()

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

# --- CORS, Static Files, Templates, DB Dependency ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://0.0.0.0:3000",
        # Add your Raspberry Pi's IP address here
        "http://192.168.1.100:3000",  # Replace with your Pi's actual IP
        "http://192.168.1.101:3000",  # Common Pi IP range
        "http://192.168.1.102:3000",  # Common Pi IP range
        "http://raspberrypi.local:3000",  # Pi's hostname
        "*"  # Temporarily allow all origins for testing
    ],
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/database", StaticFiles(directory="database"), name="database")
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

# --- Routes ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
async def health_check():
    """Simple health check endpoint for Raspberry Pi connection testing"""
    return {
        "status": "healthy",
        "message": "Face Recognition Server is running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/connection_test")
async def connection_test():
    """Test endpoint for Raspberry Pi to verify connection"""
    return {
        "status": "SUCCESS",
        "message": "Connection established successfully!",
        "server_info": {
            "name": "Face Recognition Server",
            "version": "1.0",
            "timestamp": datetime.now().isoformat()
        }
    }

@app.get("/get_users")
async def get_users(db: Session = Depends(get_db)):
    """Get all users from database for Raspberry Pi ID selection"""
    try:
        users = db.query(models.User).join(models.Department, models.User.department_id == models.Department.id, isouter=True).all()
        user_list = []
        
        for user in users:
            user_data = {
                "id_no": user.id_no,
                "full_name": user.full_name,
                "role": user.role.value if user.role else "unknown",
                "department": user.department.name if user.department else "Unknown",
                "folder_name": user.folder_name,
                "image_path": user.image_path
            }
            user_list.append(user_data)
        
        print(f"📋 Fetched {len(user_list)} users for Raspberry Pi")
        return user_list
        
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        return []

@app.get("/get_departments")
async def get_departments(db: Session = Depends(get_db)):
    """Get all departments from database for registration dropdown"""
    try:
        departments = db.query(models.Department).all()
        department_list = []
        
        for dept in departments:
            department_list.append({
                "id": dept.id,
                "name": dept.name
            })
        return {"success": True, "departments": department_list}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/get_users_json")
async def get_users_with_json_images(db: Session = Depends(get_db)):
    """Get all users with images in JSON format (Base64 encoded)"""
    try:
        users = db.query(models.User).join(models.Department, models.User.department_id == models.Department.id, isouter=True).all()
        user_list = []
        
        for user in users:
            # Convert image to JSON format
            image_json = None
            if user.image_path:
                # Construct full path to image file
                image_file_path = f"database/{user.folder_name}/{user.folder_name}.jpg"
                if os.path.exists(image_file_path):
                    image_json = ImageJSONConverter.image_file_to_json(image_file_path)
            
            user_data = {
                "id_no": user.id_no,
                "full_name": user.full_name,
                "role": user.role.value if user.role else "unknown",
                "department": user.department.name if user.department else "Unknown",
                "folder_name": user.folder_name,
                "image_path": user.image_path,
                "image_json": image_json  # New JSON image data
            }
            user_list.append(user_data)
        
        print(f"📋 Fetched {len(user_list)} users with JSON images")
        return user_list
        
    except Exception as e:
        print(f"❌ Error fetching users with JSON images: {e}")
        return []

@app.get("/get_attendance_stats")
async def get_attendance_stats(date: str = None, db: Session = Depends(get_db)):
    """Get attendance statistics for a specific date"""
    try:
        if not date:
            date = datetime.today().date()
        else:
            date = datetime.strptime(date, "%Y-%m-%d").date()
        
        # Get all attendance logs for the date
        logs = db.query(models.AttendanceLog).filter(models.AttendanceLog.log_date == date).all()
        
        # Count total entries
        total_entries = len(logs)
        
        # Count students and staff entries
        students_entered = 0
        staff_entered = 0
        
        for log in logs:
            if log.user:
                if log.user.role.value == 'student':
                    students_entered += 1
                elif log.user.role.value == 'staff':
                    staff_entered += 1
        
        # Get failed scans count for the same date
        failed_scans = db.query(models.FailedScan).filter(
            models.FailedScan.timestamp >= datetime.combine(date, datetime.min.time()),
            models.FailedScan.timestamp < datetime.combine(date + timedelta(days=1), datetime.min.time())
        ).count()
        
        stats = {
            "total_entries": total_entries,
            "students_entered": students_entered,
            "staff_entered": staff_entered,
            "failed_scans": failed_scans,
            "date": date.isoformat()  # Include the date being queried
        }
        
        print(f"📊 Stats for {date}: {stats}")
        return stats
        
    except Exception as e:
        print(f"❌ Error fetching attendance stats: {e}")
        return {
            "total_entries": 0,
            "students_entered": 0,
            "staff_entered": 0,
            "failed_scans": 0,
            "date": date.isoformat() if date else "unknown"
        }

@app.get("/get_all_time_stats")
async def get_all_time_stats(db: Session = Depends(get_db)):
    """Get all-time attendance statistics"""
    try:
        # Get all attendance logs
        logs = db.query(models.AttendanceLog).all()
        
        # Count total entries
        total_entries = len(logs)
        
        # Count students and staff entries
        students_entered = 0
        staff_entered = 0
        
        for log in logs:
            if log.user:
                if log.user.role.value == 'student':
                    students_entered += 1
                elif log.user.role.value == 'staff':
                    staff_entered += 1
        
        # Get total failed scans count
        failed_scans = db.query(models.FailedScan).count()
        
        stats = {
            "total_entries": total_entries,
            "students_entered": students_entered,
            "staff_entered": staff_entered,
            "failed_scans": failed_scans,
            "date": "all-time"
        }
        
        print(f"📊 All-time stats: {stats}")
        return stats
        
    except Exception as e:
        print(f"❌ Error fetching all-time stats: {e}")
        return {
            "total_entries": 0,
            "students_entered": 0,
            "staff_entered": 0,
            "failed_scans": 0,
            "date": "all-time"
        }

@app.get("/get_failed_scans")
async def get_failed_scans(date: str = None, limit: int = 50, db: Session = Depends(get_db)):
    """Get detailed failed scan information"""
    try:
        query = db.query(models.FailedScan).join(models.FailureType, models.FailedScan.failure_type_id == models.FailureType.id, isouter=True)
        
        if date:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
            query = query.filter(
                models.FailedScan.timestamp >= datetime.combine(target_date, datetime.min.time()),
                models.FailedScan.timestamp < datetime.combine(target_date + timedelta(days=1), datetime.min.time())
            )
        
        failed_scans = query.order_by(models.FailedScan.timestamp.desc()).limit(limit).all()
        
        result = []
        for scan in failed_scans:
            result.append({
                "id": scan.id,
                "scanned_id": scan.scanned_id,
                "failure_type": scan.failure_type_rel.name if scan.failure_type_rel else "Unknown",
                "failure_reason": scan.failure_reason,
                "image_path": scan.image_path,
                "timestamp": scan.timestamp.isoformat()
            })
        
        return {"failed_scans": result, "count": len(result)}
        
    except Exception as e:
        print(f"❌ Error fetching failed scans: {e}")
        return {"failed_scans": [], "count": 0}

@app.get("/export/csv")
def export_logs_as_pdf(db: Session = Depends(get_db)):
    """Export combined attendance logs and failed scans as PDF"""
    buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # University header styles (matching grading sheet design)
    university_style = ParagraphStyle(
        'UniversityHeader',
        parent=styles['Normal'],
        fontSize=16,
        fontName='Times-Bold',
        spaceAfter=8,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    location_style = ParagraphStyle(
        'LocationHeader',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Times-Roman',
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        fontName='Times-Bold',
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=12,
        fontName='Times-Bold',
        spaceAfter=15,
        spaceBefore=20,
        textColor=colors.black
    )
    
    # Report info and summary styles (serif font)
    report_info_style = ParagraphStyle(
        'ReportInfo',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    summary_style = ParagraphStyle(
        'Summary',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    no_data_style = ParagraphStyle(
        'NoData',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    # University header
    university_header = Paragraph("FATHER SATURNINO URIOS UNIVERSITY", university_style)
    location_header = Paragraph("Butuan City, Caraga, Philippines", location_style)
    
    # Title
    title = Paragraph("COMPLETE AUDIT LOG REPORT", title_style)
    
    # Report info
    report_info = Paragraph(f"<b>Generated on:</b> {datetime.now().strftime('%B %d, %Y at %I:%M:%S %p')}", 
                           report_info_style)
    
    elements = [university_header, location_header, title, Spacer(1, 0.2*inch), report_info, Spacer(1, 0.3*inch)]
    
    # ATTENDANCE LOGS SECTION
    attendance_title = Paragraph("ATTENDANCE LOGS", section_style)
    elements.append(attendance_title)
    
    logs = db.query(models.AttendanceLog).order_by(models.AttendanceLog.time_in.desc()).all()
    
    if not logs:
        no_attendance = Paragraph("<b>No attendance records found.</b>", no_data_style)
        elements.append(no_attendance)
    else:
        # Create attendance table data
        attendance_data = [['Log ID', 'Full Name', 'ID Number', 'Role', 'Department', 'Date', 'Time In', 'Time Out']]
        
        for log in logs:
            if log.user:
                attendance_data.append([
                    str(log.id),
                    log.user.full_name,
                    log.user.id_no,
                    log.user.role.value.title(),
                    log.user.department.name if log.user.department else "Unknown",
                    log.log_date.strftime("%Y-%m-%d"),
                    log.time_in.strftime("%I:%M:%S %p"),
                    log.time_out.strftime("%I:%M:%S %p") if log.time_out else "N/A"
                ])
        
        # Create attendance table
        attendance_table = Table(attendance_data, repeatRows=1)
        attendance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ]))
        
        attendance_summary = Paragraph(f"<b>Total Attendance Records:</b> {len(logs)}", summary_style)
        elements.extend([attendance_summary, Spacer(1, 0.1*inch), attendance_table])
    
    # Add page break before failed scans section
    elements.append(PageBreak())
    
    # FAILED SCANS SECTION
    failed_title = Paragraph("FAILED SCANS", section_style)
    elements.append(failed_title)
    
    failed_scans = db.query(models.FailedScan).join(models.FailureType, models.FailedScan.failure_type_id == models.FailureType.id, isouter=True).order_by(models.FailedScan.timestamp.desc()).all()
    
    if not failed_scans:
        no_failed = Paragraph("<b>No failed scan records found.</b>", no_data_style)
        elements.append(no_failed)
    else:
        # Create failed scans table data
        failed_data = [['Scan ID', 'Scanned ID', 'Failure Type', 'Failure Reason', 'Timestamp']]
        
        for scan in failed_scans:
            failed_data.append([
                str(scan.id),
                scan.scanned_id or "N/A",
                scan.failure_type_rel.name if scan.failure_type_rel else "Unknown",
                scan.failure_reason or "N/A",
                scan.timestamp.strftime("%Y-%m-%d %I:%M:%S %p")
            ])
        
        # Create failed scans table
        failed_table = Table(failed_data, repeatRows=1)
        failed_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc2626')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fef2f2')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef2f2')]),
        ]))
        
        failed_summary = Paragraph(f"<b>Total Failed Scans:</b> {len(failed_scans)}", summary_style)
        elements.extend([failed_summary, Spacer(1, 0.1*inch), failed_table])
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    headers = {"Content-Disposition": f"attachment; filename=complete_audit_log_{date.today().strftime('%Y-%m-%d')}.pdf"}
    return StreamingResponse(io.BytesIO(buffer.read()), headers=headers, media_type="application/pdf")

@app.get("/export/attendance")
def export_attendance_logs_pdf(db: Session = Depends(get_db)):
    """Export only attendance logs as PDF"""
    buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # University header styles (matching grading sheet design)
    university_style = ParagraphStyle(
        'UniversityHeader',
        parent=styles['Normal'],
        fontSize=16,
        fontName='Times-Bold',
        spaceAfter=8,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    location_style = ParagraphStyle(
        'LocationHeader',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Times-Roman',
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        fontName='Times-Bold',
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    # Report info and summary styles (serif font)
    report_info_style = ParagraphStyle(
        'ReportInfo',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    summary_style = ParagraphStyle(
        'Summary',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    no_data_style = ParagraphStyle(
        'NoData',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    # University header
    university_header = Paragraph("FATHER SATURNINO URIOS UNIVERSITY", university_style)
    location_header = Paragraph("Butuan City, Caraga, Philippines", location_style)
    
    # Title
    title = Paragraph("ATTENDANCE LOGS REPORT", title_style)
    
    # Report info
    report_info = Paragraph(f"<b>Generated on:</b> {datetime.now().strftime('%B %d, %Y at %I:%M:%S %p')}", 
                           report_info_style)
    
    # Get attendance logs
    logs = db.query(models.AttendanceLog).order_by(models.AttendanceLog.time_in.desc()).all()
    
    if not logs:
        no_data = Paragraph("<b>No attendance records found.</b>", no_data_style)
        elements = [university_header, location_header, title, Spacer(1, 0.2*inch), report_info, Spacer(1, 0.3*inch), no_data]
    else:
        # Create table data
        table_data = [['Log ID', 'Full Name', 'ID Number', 'Role', 'Department', 'Date', 'Time In', 'Time Out']]
        
        for log in logs:
            if log.user:
                table_data.append([
                    str(log.id),
                    log.user.full_name,
                    log.user.id_no,
                    log.user.role.value.title(),
                    log.user.department.name if log.user.department else "Unknown",
                    log.log_date.strftime("%Y-%m-%d"),
                    log.time_in.strftime("%I:%M:%S %p"),
                    log.time_out.strftime("%I:%M:%S %p") if log.time_out else "N/A"
                ])
        
        # Create table
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ]))
        
        # Summary
        summary = Paragraph(f"<b>Total Records:</b> {len(logs)}", summary_style)
        
        elements = [university_header, location_header, title, Spacer(1, 0.2*inch), report_info, Spacer(1, 0.3*inch), summary, Spacer(1, 0.2*inch), table]
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    headers = {"Content-Disposition": f"attachment; filename=attendance_logs_{date.today().strftime('%Y-%m-%d')}.pdf"}
    return StreamingResponse(io.BytesIO(buffer.read()), headers=headers, media_type="application/pdf")

@app.get("/export/failed-scans")
def export_failed_scans_pdf(db: Session = Depends(get_db)):
    """Export only failed scans as PDF"""
    buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # University header styles (matching grading sheet design)
    university_style = ParagraphStyle(
        'UniversityHeader',
        parent=styles['Normal'],
        fontSize=16,
        fontName='Times-Bold',
        spaceAfter=8,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    location_style = ParagraphStyle(
        'LocationHeader',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Times-Roman',
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        fontName='Times-Bold',
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    # Report info and summary styles (serif font)
    report_info_style = ParagraphStyle(
        'ReportInfo',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    summary_style = ParagraphStyle(
        'Summary',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    no_data_style = ParagraphStyle(
        'NoData',
        parent=styles['Normal'],
        fontSize=10,
        fontName='Times-Roman',
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    # University header
    university_header = Paragraph("FATHER SATURNINO URIOS UNIVERSITY", university_style)
    location_header = Paragraph("Butuan City, Caraga, Philippines", location_style)
    
    # Title
    title = Paragraph("FAILED SCANS REPORT", title_style)
    
    # Report info
    report_info = Paragraph(f"<b>Generated on:</b> {datetime.now().strftime('%B %d, %Y at %I:%M:%S %p')}", 
                           report_info_style)
    
    # Get failed scans
    failed_scans = db.query(models.FailedScan).join(models.FailureType, models.FailedScan.failure_type_id == models.FailureType.id, isouter=True).order_by(models.FailedScan.timestamp.desc()).all()
    
    if not failed_scans:
        no_data = Paragraph("<b>No failed scan records found.</b>", no_data_style)
        elements = [university_header, location_header, title, Spacer(1, 0.2*inch), report_info, Spacer(1, 0.3*inch), no_data]
    else:
        # Create table data
        table_data = [['Scan ID', 'Scanned ID', 'Failure Type', 'Failure Reason', 'Timestamp']]
        
        for scan in failed_scans:
            table_data.append([
                str(scan.id),
                scan.scanned_id or "N/A",
                scan.failure_type_rel.name if scan.failure_type_rel else "Unknown",
                scan.failure_reason or "N/A",
                scan.timestamp.strftime("%Y-%m-%d %I:%M:%S %p")
            ])
        
        # Create table
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc2626')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fef2f2')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef2f2')]),
        ]))
        
        # Summary
        summary = Paragraph(f"<b>Total Failed Scans:</b> {len(failed_scans)}", summary_style)
        
        elements = [university_header, location_header, title, Spacer(1, 0.2*inch), report_info, Spacer(1, 0.3*inch), summary, Spacer(1, 0.2*inch), table]
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    headers = {"Content-Disposition": f"attachment; filename=failed_scans_{date.today().strftime('%Y-%m-%d')}.pdf"}
    return StreamingResponse(io.BytesIO(buffer.read()), headers=headers, media_type="application/pdf")

@app.get("/audit-retention")
async def get_audit_retention_info(db: Session = Depends(get_db)):
    """Get audit log retention information (configurable policy)"""
    try:
        # Get current retention period
        retention_days = get_retention_days()
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        # Count logs within retention period (recent logs to keep)
        recent_attendance_logs = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.time_in >= cutoff_date
        ).count()
        
        recent_failed_scans = db.query(models.FailedScan).filter(
            models.FailedScan.timestamp >= cutoff_date
        ).count()
        
        # Count logs beyond retention period (old logs to delete)
        old_attendance_logs = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.time_in < cutoff_date
        ).count()
        
        old_failed_scans = db.query(models.FailedScan).filter(
            models.FailedScan.timestamp < cutoff_date
        ).count()
        
        return {
            "retention_period_days": retention_days,
            "current_date": datetime.now().isoformat(),
            "retention_cutoff_date": cutoff_date.isoformat(),
            "logs_within_retention": {
                "attendance_logs": recent_attendance_logs,
                "failed_scans": recent_failed_scans,
                "total": recent_attendance_logs + recent_failed_scans
            },
            "logs_beyond_retention": {
                "attendance_logs": old_attendance_logs,
                "failed_scans": old_failed_scans,
                "total": old_attendance_logs + old_failed_scans
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting audit retention info: {e}")
        return {"error": str(e)}

@app.post("/cleanup-old-logs")
async def cleanup_old_logs(db: Session = Depends(get_db)):
    """Manually trigger cleanup of logs older than configured retention period"""
    try:
        # Get current retention period
        retention_days = get_retention_days()
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        # Count logs to be deleted
        old_attendance_logs = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.time_in < cutoff_date
        ).count()
        
        old_failed_scans = db.query(models.FailedScan).filter(
            models.FailedScan.timestamp < cutoff_date
        ).count()
        
        # Delete old attendance logs
        db.query(models.AttendanceLog).filter(
            models.AttendanceLog.time_in < cutoff_date
        ).delete()
        
        # Delete old failed scans
        db.query(models.FailedScan).filter(
            models.FailedScan.timestamp < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Cleaned up {old_attendance_logs} attendance logs and {old_failed_scans} failed scans older than {retention_days} days")
        
        return {
            "success": True,
            "message": f"Successfully cleaned up {old_attendance_logs + old_failed_scans} old log entries",
            "deleted": {
                "attendance_logs": old_attendance_logs,
                "failed_scans": old_failed_scans,
                "total": old_attendance_logs + old_failed_scans
            },
            "retention_period_days": retention_days,
            "retention_cutoff_date": cutoff_date.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up old logs: {e}")
        db.rollback()
        return {"success": False, "error": str(e)}

@app.get("/retention-config")
async def get_retention_config():
    """Get current retention period configuration"""
    try:
        retention_days = get_retention_days()
        return {
            "retention_period_days": retention_days,
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}

@app.post("/retention-config")
async def set_retention_config(days: int = Form(...)):
    """Set retention period configuration"""
    try:
        if days < 1:
            return {"error": "Retention period must be at least 1 day", "success": False}
        
        if days > 365:
            return {"error": "Retention period cannot exceed 365 days", "success": False}
        
        retention_days = set_retention_days(days)
        if retention_days:
            return {
                "message": f"Retention period updated to {retention_days} days",
                "retention_period_days": retention_days,
                "success": True
            }
        else:
            return {"error": "Failed to update retention period", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Try to find admin by username first, then by email
    admin = db.query(models.Admin).filter(models.Admin.username == form_data.username).first()
    if not admin:
        admin = db.query(models.Admin).filter(models.Admin.email == form_data.username).first()
    
    if not admin or not auth.verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username/email or password", headers={"WWW-Authenticate": "Bearer"})
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(data={"sub": admin.username}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/verify-email")
async def verify_email(email: str = Form(...), db: Session = Depends(get_db)):
    """Verify if email exists in admin database"""
    try:
        admin = db.query(models.Admin).filter(models.Admin.email == email).first()
        if not admin:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
        
        return {"message": "Email verified successfully", "username": admin.username}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.post("/reset-password")
async def reset_password(email: str = Form(...), new_password: str = Form(...), db: Session = Depends(get_db)):
    """Reset admin password after email verification"""
    try:
        # Find admin by email
        admin = db.query(models.Admin).filter(models.Admin.email == email).first()
        if not admin:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
        
        # Hash the new password
        hashed_password = auth.get_password_hash(new_password)
        
        # Update the password in database
        admin.hashed_password = hashed_password
        db.commit()
        
        return {"message": "Password updated successfully"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# --- HARDWARE INTEGRATION ENDPOINTS ---
@app.post("/ping_test")
async def ping_test_with_image(image: UploadFile = File(...)):
    print(f"\n--- PING TEST INITIATED ---")
    print(f"✅ Received image '{image.filename}' from a client.")
    print(f"✅ Connection is working successfully!")
    print(f"---------------------------\n")
    return {"status": "SUCCESS", "message": "Image received successfully by the server."}

@app.post("/verify")
async def verify_entry(id_no: str = Form(...), image: UploadFile = File(...), db: Session = Depends(get_db)):
    print(f"\n--- Verification Request Received ---")
    print(f"Scanned ID No: {id_no}")
    print(f"Image filename: {image.filename}")
    print(f"Image content type: {image.content_type}")
    
    contents = await image.read()
    print(f"Image size: {len(contents)} bytes")
    
    nparr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    print(f"Decoded frame shape: {frame.shape}")
    
    recognized_user = None
    try:
        frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        print("Running YOLOv8 face detection...")
        # OPTIMIZATION: Reduced image size from 320 → 256 → 224 for faster detection
        # 224 is optimal balance between speed and accuracy for face detection
        results = face_system.detector(frame, verbose=False, imgsz=224)
        
        if results and results[0].boxes.data.tolist():
            detections = results[0].boxes.data.tolist()
            print(f"YOLOv8 detected {len(detections)} faces")
            
            detection = detections[0]  # Take first detection
            x1, y1, x2, y2, confidence, _ = detection
            print(f"Face detection box: ({x1:.1f}, {y1:.1f}, {x2:.1f}, {y2:.1f}), confidence: {confidence:.3f}")
            
            # ANTI-SPOOFING: Check if this is a live face
            print("Running anti-spoofing liveness detection...")
            is_live, liveness_reason = face_system.detect_liveness(frame, (x1, y1, x2, y2))
            print(f"Liveness check result: {is_live} - {liveness_reason}")
            
            if not is_live:
                print(f"🚫 SPOOFING DETECTED: {liveness_reason}")
                # Log failed scan due to spoofing
                log_failed_scan(db, id_no, "Spoofing Detected", f"Photo/fake face detected")
                
                return {
                    "status": "FAIL_SPOOFING_DETECTED",
                    "message": "Photo or fake face detected. Please use a live camera.",
                    "failure_reason": f"Spoofing detected - {liveness_reason}",
                    "timestamp": datetime.now().isoformat()
                }
            
            face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
            print(f"Cropped face image size: {face_image.size}")
            
            print("Getting FaceNet embedding...")
            current_embedding = face_system.get_embedding(face_image)
            
            if current_embedding is not None:
                print("Comparing with known faces...")
                best_match_name, min_distance = None, float('inf')
                
                for name, known_embedding in face_system.known_face_embeddings.items():
                    dist = (current_embedding - known_embedding).norm().item()
                    print(f"Distance to {name}: {dist:.3f}")
                    if dist < min_distance:
                        min_distance, best_match_name = dist, name
                
                print(f"Best match: {best_match_name} with distance: {min_distance:.3f}")
                
                if best_match_name and min_distance < 1.0:  # Balanced threshold
                    recognized_user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                    if recognized_user:
                        print(f"Face Recognized As: {recognized_user.full_name} ({recognized_user.id_no})")
                else:
                    print(f"No confident match found (best distance: {min_distance:.3f}, threshold: 1.0)")
            else:
                print("Failed to get FaceNet embedding")
        else:
            print("No faces detected by YOLOv8")
            
    except Exception as e:
        print(f"An error occurred during face recognition: {e}")
        import traceback
        traceback.print_exc()
    scanned_user = db.query(models.User).filter(models.User.id_no == id_no).first()
    if not scanned_user:
        print("❌ Final Result: FAIL (Scanned ID does not exist in database)")
        log_failed_scan(db, id_no, "ID Not Found", f"Scanned ID '{id_no}' does not exist in database")
        return {"status": "FAIL_ID_NOT_FOUND"}
    
    # Check if YOLOv8 detected any faces at all
    faces_detected = False
    try:
        if results and results[0].boxes.data.tolist():
            faces_detected = True
    except:
        faces_detected = False
    
    if not faces_detected:
        print("❌ Final Result: FAIL (No face detected in image)")
        # Note: Not logging as failed scan - no face detected is not a security issue
        return {"status": "FAIL_NO_FACE"}
    
    if not recognized_user:
        print("❌ Final Result: MISMATCH (ID and face do not match)")
        log_failed_scan(db, id_no, "Face Mismatch", f"Face mismatch - ID used ({id_no})")
        return {
            "status": "MISMATCH",
            "scanned_user": {
                "full_name": scanned_user.full_name,
                "id_no": scanned_user.id_no,
                "role": scanned_user.role.value,
                "department": scanned_user.department.name if scanned_user.department else "Unknown",
                "image_path": scanned_user.image_path,
                "folder_name": scanned_user.folder_name
            }
        }
    
    if scanned_user.id == recognized_user.id:
        # --- UPDATE ATTENDANCE LOG ---
        current_time = datetime.now()
        today = date.today()
        
        # Check for the MOST RECENT attendance log for today (to support multiple cycles)
        existing_log = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.user_id == recognized_user.id,
            models.AttendanceLog.log_date == today
        ).order_by(models.AttendanceLog.time_in.desc()).first()
        
        if existing_log:
            if existing_log.time_out is None:
                # User is checking out (first scan had TIME IN, second scan is TIME OUT)
                existing_log.time_out = current_time
                db.commit()
                status_message = "TIME OUT"
                log_time = existing_log.time_out.strftime("%I:%M:%S %p")
                print(f"✅ {recognized_user.full_name} checked OUT at {log_time}")
            else:
                # User already completed a cycle (TIME IN + TIME OUT)
                # Start a NEW cycle by creating a new TIME IN record
                new_log = models.AttendanceLog(
                    user_id=recognized_user.id,
                    time_in=current_time,
                    log_date=today
                )
                db.add(new_log)
                db.commit()
                status_message = "TIME IN"
                log_time = new_log.time_in.strftime("%I:%M:%S %p")
                print(f"✅ {recognized_user.full_name} starting NEW cycle - checked IN at {log_time}")
        else:
            # User is checking in (first scan)
            new_log = models.AttendanceLog(
                user_id=recognized_user.id,
                time_in=current_time,
                log_date=today
            )
            db.add(new_log)
            db.commit()
            status_message = "TIME IN"
            log_time = new_log.time_in.strftime("%I:%M:%S %p")
            print(f"✅ {recognized_user.full_name} checked IN at {log_time}")
        
        print("✅ Final Result: SUCCESS (ID and Face match)")
        return {
            "status": "SUCCESS",
            "user": {
                "full_name": recognized_user.full_name,
                "id_no": recognized_user.id_no,
                "role": recognized_user.role.value,
                "department": recognized_user.department.name if recognized_user.department else "Unknown",
                "image_path": recognized_user.image_path,
                "folder_name": recognized_user.folder_name
            },
            "attendance": {
                "action": status_message,
                "time": log_time,
                "date": today.strftime("%Y-%m-%d")
            }
        }
    else:
        print(f"❌ Final Result: MISMATCH (Scanned ID '{scanned_user.full_name}' but face is '{recognized_user.full_name}')")
        log_failed_scan(db, id_no, "Face Mismatch", f"Face mismatch - ID used ({id_no})")
        return {
            "status": "MISMATCH",
            "scanned_user": {
                "full_name": scanned_user.full_name,
                "id_no": scanned_user.id_no,
                "role": scanned_user.role.value,
                "department": scanned_user.department.name if scanned_user.department else "Unknown",
                "image_path": scanned_user.image_path,
                "folder_name": scanned_user.folder_name
            }
        }

@app.post("/log_failed_scan")
async def log_failed_scan_endpoint(
    scanned_id: str = Body(...),
    failure_type: str = Body(...),
    failure_reason: str = Body(...),
    db: Session = Depends(get_db)
):
    """
    Log a failed scan attempt (called from frontend when mismatch is detected)
    """
    try:
        log_failed_scan(db, scanned_id, failure_type, failure_reason)
        return {
            "status": "SUCCESS",
            "message": "Failed scan logged successfully"
        }
    except Exception as e:
        print(f"❌ Error logging failed scan: {e}")
        return {
            "status": "ERROR",
            "message": str(e)
        }

async def broadcast_to_arduino(command: str):
    """
    Broadcast command to Arduino via WebSocket connections
    Commands: SUCCESS, FAIL, OPEN_GATE, CLOSE_GATE
    """
    print(f"📡 Broadcasting to Arduino: {command}")
    
    for websocket in rfid_websocket_connections.copy():
        try:
            await websocket.send_text(command)
            print(f"✅ Sent '{command}' to Arduino bridge")
        except Exception as e:
            print(f"❌ Error sending to Arduino: {e}")
            rfid_websocket_connections.discard(websocket)

@app.post("/verify_face_first")
async def verify_face_first(image: UploadFile = File(...), id_no: str = Form(None), db: Session = Depends(get_db)):
    """
    FAST VERIFICATION: Face Recognition First, Then ID Scan Confirmation
    1. Capture and recognize face immediately (FAST)
    2. Return recognized user info instantly
    3. Verify with ID scan for final confirmation (REQUIRED for attendance)
    
    Note: If id_no is not provided, face recognition happens but attendance is NOT logged yet.
          ID scan is required to complete the verification and log attendance.
    """
    print(f"\n--- FAST VERIFICATION: Face Recognition First ---")
    print(f"Image filename: {image.filename}")
    if id_no:
        print(f"Optional ID provided: {id_no}")
    
    contents = await image.read()
    nparr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Reset anti-spoofing detection state for fresh verification
    # This prevents false positives from previous detection history
    face_system.reset_detection_state()
    print("🔄 Detection state reset for new verification")
    
    recognized_user = None
    try:
        frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        # OBJECT DETECTION: SKIPPED for speed optimization
        # Object detection adds ~200-300ms per scan
        # Can be re-enabled if spoofing becomes an issue
        # is_suspicious, detected_objects = face_system.detect_objects_in_frame(frame)
        
        print("Running YOLOv8 face detection...")
        # OPTIMIZATION: Reduced image size from 320 → 256 → 224 for faster detection
        # 224 is optimal balance between speed and accuracy for face detection
        results = face_system.detector(frame, verbose=False, imgsz=224)
        
        if results and results[0].boxes.data.tolist():
            detections = results[0].boxes.data.tolist()
            print(f"YOLOv8 detected {len(detections)} faces")
            
            # UNIVERSITY FIX: If multiple faces, scan the LARGEST face (closest person)
            # This allows scanning even with people in background
            if len(detections) > 1:
                print(f"⚠️ Multiple faces detected ({len(detections)}). Selecting LARGEST face (closest person).")
                # Find the largest face by area (width * height)
                largest_detection = max(detections, key=lambda d: (d[2] - d[0]) * (d[3] - d[1]))
                detection = largest_detection
                print(f"Selected face: ({largest_detection[0]:.1f}, {largest_detection[1]:.1f}, {largest_detection[2]:.1f}, {largest_detection[3]:.1f})")
            else:
                detection = detections[0]  # Take first detection if only one face
            x1, y1, x2, y2, confidence, _ = detection
            print(f"Face detection box: ({x1:.1f}, {y1:.1f}, {x2:.1f}, {y2:.1f}), confidence: {confidence:.3f}")
            
            # FACE QUALITY CHECK: Ensure face is large enough and well-captured
            face_width = x2 - x1
            face_height = y2 - y1
            face_area = face_width * face_height
            frame_area = frame.shape[0] * frame.shape[1]
            face_ratio = face_area / frame_area
            
            print(f"Face size: {face_width:.1f}x{face_height:.1f}, Area ratio: {face_ratio:.3f}")
            
            # Reject if face is too small (less than 8% of frame) or detection confidence is too low
            if face_ratio < 0.08:
                print(f"❌ Face too small: {face_ratio:.3f} < 0.08 (only {face_ratio*100:.1f}% of frame)")
                return {"status": "FAIL_NO_FACE", "message": "Face too small or partially visible - please move closer"}
            
            if confidence < 0.6:
                print(f"❌ Detection confidence too low: {confidence:.3f} < 0.6")
                return {"status": "FAIL_NO_FACE", "message": "Face not clearly visible - please face the camera"}
            
            if face_width < 80 or face_height < 80:
                print(f"❌ Face dimensions too small: {face_width:.1f}x{face_height:.1f} (minimum 80x80)")
                return {"status": "FAIL_NO_FACE", "message": "Face too small - please move closer to camera"}
            
            print(f"✅ Face quality check passed: size={face_width:.1f}x{face_height:.1f}, ratio={face_ratio:.3f}, conf={confidence:.3f}")
            
            # ANTI-SPOOFING: Check if this is a live face
            print("Running anti-spoofing liveness detection...")
            is_live, liveness_reason = face_system.detect_liveness(frame, (x1, y1, x2, y2))
            print(f"Liveness check result: {is_live} - {liveness_reason}")
            
            if not is_live:
                print(f"🚫 LIVENESS CHECK FAILED: {liveness_reason}")
                # NOTE: Don't log this as a failed scan during continuous scanning
                # Liveness failures during scanning are often false positives (lighting, motion, etc.)
                # Only log spoofing attempts during confirmed identity verification (with ID)
                
                return {
                    "status": "FAIL_SPOOFING_DETECTED",
                    "message": "Photo or fake face detected. Please use a live camera.",
                    "failure_reason": f"Spoofing detected - {liveness_reason}",
                    "timestamp": datetime.now().isoformat()
                }
            
            face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
            print(f"Cropped face image size: {face_image.size}")
            
            print("Getting FaceNet embedding...")
            current_embedding = face_system.get_embedding(face_image)
            
            if current_embedding is not None:
                print("Comparing with known faces...")
                best_match_name, min_distance = None, float('inf')
                
                for name, known_embedding in face_system.known_face_embeddings.items():
                    dist = (current_embedding - known_embedding).norm().item()
                    if dist < min_distance:
                        min_distance, best_match_name = dist, name
                
                # ACCURACY IMPROVEMENT: Calculate second-best match for confidence margin
                sorted_matches = []
                for name, known_embedding in face_system.known_face_embeddings.items():
                    dist = (current_embedding - known_embedding).norm().item()
                    sorted_matches.append((name, dist))
                
                sorted_matches.sort(key=lambda x: x[1])  # Sort by distance (ascending)
                
                if len(sorted_matches) > 0:
                    best_match_name, min_distance = sorted_matches[0]
                    
                    # DEBUGGING: Show ALL distances to diagnose the issue
                    print("ALL MATCH DISTANCES:")
                    for name, dist in sorted_matches:
                        print(f"  - {name}: {dist:.3f}")
                    
                    # Calculate confidence margin if there's a second match
                    confidence_margin = 0.0
                    if len(sorted_matches) > 1:
                        second_best_distance = sorted_matches[1][1]
                        confidence_margin = second_best_distance - min_distance
                        print(f"Best match: {best_match_name} (distance: {min_distance:.3f})")
                        print(f"Second best: {sorted_matches[1][0]} (distance: {second_best_distance:.3f})")
                        print(f"Confidence margin: {confidence_margin:.3f}")
                    else:
                        print(f"Best match: {best_match_name} (distance: {min_distance:.3f}) [Only one user in database]")
                    
                    # FINAL BALANCED MATCHING: Optimized for real-world photo quality
                    # Threshold: 0.85 (very strict to prevent misidentification)
                    # Confidence margin: 0.10 (prevents similar-face confusion while allowing valid matches)
                    
                    # SECURITY FIX: Use very strict threshold (0.85) to prevent misidentification
                    # This ensures only very confident matches are accepted
                    if min_distance < 0.85:  # Very strict threshold to prevent false positives
                        # If only one person in database, still check if distance is reasonable
                        if len(sorted_matches) == 1:
                            recognized_user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                            if recognized_user:
                                print(f"✅ Face Recognized As: {recognized_user.full_name} ({recognized_user.id_no}) [Only user - distance: {min_distance:.3f}]")
                        # If clear winner (reasonable margin), accept it
                        elif confidence_margin >= 0.10:
                            recognized_user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                            if recognized_user:
                                print(f"✅ Face Recognized As: {recognized_user.full_name} ({recognized_user.id_no}) [High confidence - margin: {confidence_margin:.3f}]")
                        else:
                            # TOO AMBIGUOUS - Reject to prevent wrong person
                            # Better to say "not recognized" than identify wrong person!
                            print(f"⚠️ AMBIGUOUS MATCH: Margin too low ({confidence_margin:.3f} < 0.10)")
                            print(f"   Best: {best_match_name} ({min_distance:.3f})")
                            print(f"   Second: {sorted_matches[1][0]} ({sorted_matches[1][1]:.3f})")
                            print(f"   REJECTING to prevent misidentification of similar faces")
                            # Don't set recognized_user - system will show "Face not recognized"
                    else:
                        print(f"❌ No confident match found (best distance: {min_distance:.3f} >= threshold: 0.85)")
                else:
                    print(f"❌ No faces in database to compare against")
            else:
                print("Failed to get FaceNet embedding")
        else:
            print("❌ No faces detected by YOLOv8")
            # Note: Not logging as failed scan - no face detected is not a security issue
            return {"status": "FAIL_NO_FACE", "message": "No face detected in image"}
            
    except Exception as e:
        print(f"❌ Error during face recognition: {e}")
        import traceback
        traceback.print_exc()
        # Don't log system errors as failed scans - it's not the user's fault
        return {"status": "FAIL_SYSTEM_ERROR", "message": "Face recognition system error"}
    
    # If no face was recognized
    if not recognized_user: 
        # IMPORTANT: Distinguish between "poor scan quality" vs "definitely not in database"
        # Very narrow gray zone (0.85-0.95) - only for slight repositioning
        # Show "Face Not Recognized" for distances > 0.95 (not in database)
        
        if 'min_distance' in locals() and min_distance < 0.95:
            # Scan quality issue - person might be in database but angle/lighting is poor
            print(f"⚠️ Poor scan quality: Best distance {min_distance:.3f} is close but not confident")
            print(f"   Silently retrying - not logging as failed scan")
            return {
                "status": "FAIL_NO_FACE",  # Treat as "no face" to trigger silent retry
                "message": "Please position your face clearly in the camera"
            }
        else:
            # Definitely not in database - check cooldown before showing error
            current_time = time.time()
            cooldown_key = "face_not_recognized"  # Global cooldown for all failed recognitions
            
            # Check if we're still in cooldown period
            if cooldown_key in last_failed_recognition_time:
                time_since_last = current_time - last_failed_recognition_time[cooldown_key]
                if time_since_last < FAILED_RECOGNITION_COOLDOWN:
                    # Still in cooldown - silently retry instead of showing error
                    print(f"⏳ Cooldown active: {FAILED_RECOGNITION_COOLDOWN - time_since_last:.1f}s remaining")
                    return {
                        "status": "FAIL_NO_FACE",  # Silent retry during cooldown
                        "message": "Please position your face clearly in the camera"
                    }
            
            # Cooldown expired or first time - show error and update cooldown
            last_failed_recognition_time[cooldown_key] = current_time
            distance_info = f" (best distance: {min_distance:.3f})" if 'min_distance' in locals() else ""
            print(f"❌ Final Result: Face not recognized{distance_info}")
            log_failed_scan(db, id_no or "UNKNOWN", "Face Mismatch", "Face not found in database")
            return {
                "status": "FAIL_FACE_NOT_RECOGNIZED",
                "message": "Face not recognized in database"
            }
    
    # If ID was provided, verify it matches
    if id_no:
        if recognized_user.id_no != id_no:
            print(f"⚠️ ID Mismatch: Face says '{recognized_user.id_no}' but ID scan says '{id_no}'")
            log_failed_scan(db, id_no, "Face Mismatch", f"Face recognized as {recognized_user.full_name} but ID scanned as {id_no}")
            
            # Send FAIL command to Arduino (keep gate closed, red LED)
            await broadcast_to_arduino("FAIL")
            
            return {
                "status": "MISMATCH_WARNING",
                "message": "Face and ID don't match",
                "recognized_user": {
                    "full_name": recognized_user.full_name,
                    "id_no": recognized_user.id_no,
                    "role": recognized_user.role.value,
                    "department": recognized_user.department.name if recognized_user.department else "Unknown",
                },
                "scanned_id": id_no
            }
        
        # SUCCESS - ID matches face, log attendance
        current_time = datetime.now()
        today = date.today()
        
        # Check for the MOST RECENT attendance log for today (to support multiple cycles)
        existing_log = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.user_id == recognized_user.id,
            models.AttendanceLog.log_date == today
        ).order_by(models.AttendanceLog.time_in.desc()).first()
        
        if existing_log:
            if existing_log.time_out is None:
                # User is checking out (first scan had TIME IN, second scan is TIME OUT)
                existing_log.time_out = current_time
                db.commit()
                status_message = "TIME OUT"
                log_time = existing_log.time_out.strftime("%I:%M:%S %p")
                print(f"✅ {recognized_user.full_name} checked OUT at {log_time}")
            else:
                # User already completed a cycle (TIME IN + TIME OUT)
                # Start a NEW cycle by creating a new TIME IN record
                new_log = models.AttendanceLog(
                    user_id=recognized_user.id,
                    time_in=current_time,
                    log_date=today
                )
                db.add(new_log)
                db.commit()
                status_message = "TIME IN"
                log_time = new_log.time_in.strftime("%I:%M:%S %p")
                print(f"✅ {recognized_user.full_name} starting NEW cycle - checked IN at {log_time}")
        else:
            # User is checking in (first scan)
            new_log = models.AttendanceLog(
                user_id=recognized_user.id,
                time_in=current_time,
                log_date=today
            )
            db.add(new_log)
            db.commit()
            status_message = "TIME IN"
            log_time = new_log.time_in.strftime("%I:%M:%S %p")
            print(f"✅ {recognized_user.full_name} checked IN at {log_time}")
        
        print("✅ Final Result: SUCCESS - Face + ID Match!")
        
        # CRITICAL FIX: Reset anti-spoofing state after successful scan
        # This prevents false positives for the next person
        face_system.reset_detection_state()
        print("🔄 Anti-spoofing state reset - ready for next person")
        
        # Send SUCCESS command to Arduino via WebSocket (open gate, green LED)
        await broadcast_to_arduino("SUCCESS")
        # Delay to let Arduino process SUCCESS (LED, beep) before sending OPEN_GATE
        await asyncio.sleep(0.5)
        await broadcast_to_arduino("OPEN_GATE")
        
        return {
            "status": "SUCCESS",
            "message": "Face and ID verified successfully",
            "user": {
                "full_name": recognized_user.full_name,
                "id_no": recognized_user.id_no,
                "role": recognized_user.role.value,
                "department": recognized_user.department.name if recognized_user.department else "Unknown",
                "image_path": recognized_user.image_path,
                "folder_name": recognized_user.folder_name
            },
            "attendance": {
                "action": status_message,
                "time": log_time,
                "date": today.strftime("%Y-%m-%d")
            },
            "id_verified": True
        }
    
    # If no ID was provided, just return face recognition result WITHOUT logging attendance
    print("✅ Face Recognized - Waiting for ID scan to complete verification")
    
    # NOTE: Don't reset anti-spoofing state here yet - waiting for ID verification
    # Will reset after full SUCCESS or if person walks away (timeout)
    
    return {
        "status": "SUCCESS",
        "message": "Face recognized - Please scan ID to confirm",
        "user": {
            "full_name": recognized_user.full_name,
            "id_no": recognized_user.id_no,
            "role": recognized_user.role.value,
            "department": recognized_user.department.name if recognized_user.department else "Unknown",
            "image_path": recognized_user.image_path,
            "folder_name": recognized_user.folder_name
        },
        "id_verified": False
    }

@app.post("/verify_json")
async def verify_entry_with_json_images(id_no: str = Form(...), image: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Verify entry and return response with images in JSON format
    Same as /verify endpoint but returns Base64 encoded images
    """
    print(f"\n--- JSON Verification Request Received ---")
    print(f"Scanned ID No: {id_no}")
    
    # Use the same verification logic as the original verify endpoint
    contents = await image.read()
    nparr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Convert captured image to JSON format
    captured_image_json = ImageJSONConverter.numpy_array_to_json(frame)
    
    recognized_user = None
    try:
        frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        results = face_system.detector(frame, verbose=False, imgsz=320)
        
        if results and results[0].boxes.data.tolist():
            detections = results[0].boxes.data.tolist()
            detection = detections[0]
            x1, y1, x2, y2, confidence, _ = detection
            
            face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
            current_embedding = face_system.get_embedding(face_image)
            
            if current_embedding is not None:
                best_match_name, min_distance = None, float('inf')
                
                for name, known_embedding in face_system.known_face_embeddings.items():
                    dist = (current_embedding - known_embedding).norm().item()
                    if dist < min_distance:
                        min_distance, best_match_name = dist, name
                
                # FINAL BALANCED MATCHING: Optimized threshold
                if best_match_name and min_distance < 1.4:  # Balanced threshold
                    recognized_user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                    
    except Exception as e:
        print(f"Face recognition error: {e}")
    
    scanned_user = db.query(models.User).filter(models.User.id_no == id_no).first()
    
    if not scanned_user:
        log_failed_scan(db, id_no, "ID Not Found", f"Scanned ID '{id_no}' does not exist in database")
        return {
            "status": "FAIL_ID_NOT_FOUND",
            "captured_image": captured_image_json,
            "timestamp": datetime.now().isoformat()
        }
    
    # Get user's image in JSON format
    user_image_json = None
    if scanned_user.image_path:
        image_file_path = f"database/{scanned_user.folder_name}/{scanned_user.folder_name}.jpg"
        if os.path.exists(image_file_path):
            user_image_json = ImageJSONConverter.image_file_to_json(image_file_path)
    
    faces_detected = False
    try:
        if results and results[0].boxes.data.tolist():
            faces_detected = True
    except:
        faces_detected = False
    
    if not faces_detected:
        # Note: Not logging as failed scan - no face detected is not a security issue
        return {
            "status": "FAIL_NO_FACE",
            "captured_image": captured_image_json,
            "scanned_user": {
                "full_name": scanned_user.full_name,
                "id_no": scanned_user.id_no,
                "role": scanned_user.role.value,
                "department": scanned_user.department.name if scanned_user.department else "Unknown",
                "image_path": scanned_user.image_path,
                "image_json": user_image_json
            },
            "timestamp": datetime.now().isoformat()
        }
    
    if not recognized_user:
        log_failed_scan(db, id_no, "Face Mismatch", f"Face mismatch - ID used ({id_no})")
        return {
            "status": "MISMATCH",
            "captured_image": captured_image_json,
            "scanned_user": {
                "full_name": scanned_user.full_name,
                "id_no": scanned_user.id_no,
                "role": scanned_user.role.value,
                "department": scanned_user.department.name if scanned_user.department else "Unknown",
                "image_path": scanned_user.image_path,
                "image_json": user_image_json
            },
            "timestamp": datetime.now().isoformat()
        }
    
    if scanned_user.id == recognized_user.id:
        # Successful verification - log attendance
        current_time = datetime.now()
        today = date.today()
        
        # Check for the MOST RECENT attendance log for today (to support multiple cycles)
        existing_log = db.query(models.AttendanceLog).filter(
            models.AttendanceLog.user_id == recognized_user.id,
            models.AttendanceLog.log_date == today
        ).order_by(models.AttendanceLog.time_in.desc()).first()
        
        if existing_log:
            if existing_log.time_out is None:
                # User is checking out (first scan had TIME IN, second scan is TIME OUT)
                existing_log.time_out = current_time
                db.commit()
                status_message = "TIME OUT"
                log_time = existing_log.time_out.strftime("%I:%M:%S %p")
            else:
                # User already completed a cycle (TIME IN + TIME OUT)
                # Start a NEW cycle by creating a new TIME IN record
                new_log = models.AttendanceLog(
                    user_id=recognized_user.id,
                    time_in=current_time,
                    log_date=today
                )
                db.add(new_log)
                db.commit()
                status_message = "TIME IN"
                log_time = new_log.time_in.strftime("%I:%M:%S %p")
        else:
            # User is checking in (first scan)
            new_log = models.AttendanceLog(
                user_id=recognized_user.id,
                time_in=current_time,
                log_date=today
            )
            db.add(new_log)
            db.commit()
            status_message = "TIME IN"
            log_time = new_log.time_in.strftime("%I:%M:%S %p")
        
        return {
            "status": "SUCCESS",
            "captured_image": captured_image_json,
            "user": {
                "full_name": recognized_user.full_name,
                "id_no": recognized_user.id_no,
                "role": recognized_user.role.value,
                "department": recognized_user.department.name if recognized_user.department else "Unknown",
                "image_path": recognized_user.image_path,
                "image_path": scanned_user.image_path,
                "image_json": user_image_json
            },
            "attendance": {
                "action": status_message,
                "time": log_time,
                "date": today.strftime("%Y-%m-%d")
            },
            "timestamp": datetime.now().isoformat()
        }
    else:
        log_failed_scan(db, id_no, "Face Mismatch", f"Face mismatch - ID used ({id_no})")
        return {
            "status": "MISMATCH",
            "captured_image": captured_image_json,
            "scanned_user": {
                "full_name": scanned_user.full_name,
                "id_no": scanned_user.id_no,
                "role": scanned_user.role.value,
                "department": scanned_user.department.name if scanned_user.department else "Unknown",
                "image_path": scanned_user.image_path,
                "image_json": user_image_json
            },
            "timestamp": datetime.now().isoformat()
        }

# --- Real-Time Recognition Logic (WebSocket) ---
def recognition_thread_worker(loop: asyncio.AbstractEventLoop, websocket: WebSocket, db: Session, distance_threshold: float):
    # This entire function for the dashboard's live view remains unchanged.
    # ...
    # (The existing correct WebSocket logic goes here)
    # ...
    asyncio.set_event_loop(loop)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened(): print("THREAD ERROR: Could not open video stream."); return
    print("THREAD INFO: Camera opened. Starting recognition loop.")
    
    last_scan_times = {}
    COOLDOWN_SECONDS = 5
    
    # Add 3-second delay before first scan
    print("THREAD INFO: Waiting 3 seconds before starting face recognition scanning...")
    delay_start = time.time()
    scanning_started = False
    
    while not shutdown_event.is_set() and websocket.client_state.name == 'CONNECTED':
        ret, frame = cap.read()
        if not ret: time.sleep(0.1); continue
        latest_scan_data = None
        
        # Check if we're still in the 3-second delay period
        if not scanning_started and time.time() - delay_start < 3:
            # During delay period: send stats but don't process faces
            today = date.today()
            total_entries_today = db.query(models.AttendanceLog).filter(models.AttendanceLog.log_date == today).count()
            student_entries_today = db.query(models.AttendanceLog).join(models.User).filter(models.AttendanceLog.log_date == today, models.User.role == models.RoleEnum.student).count()
            staff_entries_today = db.query(models.AttendanceLog).join(models.User).filter(models.AttendanceLog.log_date == today, models.User.role == models.RoleEnum.staff).count()
            failed_scans_today = db.query(models.FailedScan).filter(
                models.FailedScan.timestamp >= datetime.combine(today, datetime.min.time()),
                models.FailedScan.timestamp < datetime.combine(today + timedelta(days=1), datetime.min.time())
            ).count()
            
            payload = {"stats": {"total_entries": total_entries_today, "students_entered": student_entries_today, "staff_entered": staff_entries_today, "failed_scans": failed_scans_today}, "latest_scan": None}
            if not shutdown_event.is_set():
                asyncio.run_coroutine_threadsafe(websocket.send_json(payload), loop)
            time.sleep(0.1)
            continue
        elif not scanning_started:
            print("THREAD INFO: Starting face recognition scanning now!")
            # Reset anti-spoofing state for new session
            face_system.reset_detection_state()
            print("🔄 Face recognition system reset for new session")
            scanning_started = True
            
        try:
            results = face_system.detector(frame, verbose=False, imgsz=320)
            frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            best_match_name, min_distance = None, float('inf')
            for detection in results[0].boxes.data.tolist():
                x1, y1, x2, y2, _, _ = detection
                
                # ANTI-SPOOFING: Check if this is a live face
                is_live, liveness_reason = face_system.detect_liveness(frame, (x1, y1, x2, y2))
                
                if not is_live:
                    print(f"🚫 LIVENESS CHECK FAILED: {liveness_reason}")
                    # NOTE: Don't log liveness failures during continuous scanning
                    # These are often false positives (lighting, motion, etc.)
                    continue  # Skip this detection and try next frame
                
                face_image = frame_pil.crop((int(x1), int(y1), int(x2), int(y2)))
                current_embedding = face_system.get_embedding(face_image)
                if current_embedding is not None:
                    for name, known_embedding in face_system.known_face_embeddings.items():
                        dist = (current_embedding - known_embedding).norm().item()
                        if dist < min_distance: min_distance, best_match_name = dist, name
            # FINAL BALANCED MATCHING: Use optimized threshold (1.4)
            if best_match_name and min_distance < 1.4:
                user = db.query(models.User).filter(models.User.folder_name == best_match_name).first()
                if user:
                    current_time = datetime.now()
                    last_scan = last_scan_times.get(user.id)
                    if not last_scan or (current_time - last_scan).total_seconds() > COOLDOWN_SECONDS:
                        last_scan_times[user.id] = current_time
                        today = date.today()
                        existing_log = db.query(models.AttendanceLog).filter(models.AttendanceLog.user_id == user.id, models.AttendanceLog.log_date == today).order_by(models.AttendanceLog.time_in.desc()).first()
                        if existing_log:
                            if existing_log.time_out is None:
                                existing_log.time_out = current_time; db.commit(); status_message = "Time Out"; log_time = existing_log.time_out.strftime("%I:%M:%S %p")
                            else:
                                new_log = models.AttendanceLog(user_id=user.id, time_in=current_time, log_date=today); db.add(new_log); db.commit(); status_message = "Time In"; log_time = new_log.time_in.strftime("%I:%M:%S %p")
                        else:
                            new_log = models.AttendanceLog(user_id=user.id, time_in=current_time, log_date=today); db.add(new_log); db.commit(); status_message = "Time In"; log_time = new_log.time_in.strftime("%I:%M:%S %p")
                        latest_scan_data = {"full_name": user.full_name, "id_no": user.id_no, "image_path": user.image_path, "role": user.role.value, "department": user.department.name if user.department else "Unknown", "status": status_message, "log_time": log_time}
            today = date.today()
            total_entries_today = db.query(models.AttendanceLog).filter(models.AttendanceLog.log_date == today).count()
            student_entries_today = db.query(models.AttendanceLog).join(models.User).filter(models.AttendanceLog.log_date == today, models.User.role == models.RoleEnum.student).count()
            staff_entries_today = db.query(models.AttendanceLog).join(models.User).filter(models.AttendanceLog.log_date == today, models.User.role == models.RoleEnum.staff).count()
            
            # Get failed scans count for today
            failed_scans_today = db.query(models.FailedScan).filter(
                models.FailedScan.timestamp >= datetime.combine(today, datetime.min.time()),
                models.FailedScan.timestamp < datetime.combine(today + timedelta(days=1), datetime.min.time())
            ).count()
            
            payload = {"stats": {"total_entries": total_entries_today, "students_entered": student_entries_today, "staff_entered": staff_entries_today, "failed_scans": failed_scans_today}, "latest_scan": latest_scan_data}
            if not shutdown_event.is_set():
                asyncio.run_coroutine_threadsafe(websocket.send_json(payload), loop)
            time.sleep(0.1)
        except Exception as e:
            print(f"Error in recognition thread: {e}"); break
    cap.release()
    print("THREAD INFO: Shutdown signaled. Camera released, thread finishing.")

# --- WebSocket Endpoint ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    await websocket.accept()
    print("Client connected via WebSocket.")
    
    # Add to RFID connections for real-time updates
    rfid_websocket_connections.add(websocket)
    print(f"WebSocket connection added. Total connections: {len(rfid_websocket_connections)}")
    
    # Wait for messages from client
    try:
        while True:
            data = await websocket.receive_text()
            print(f"Received WebSocket message: {data}")
            
            if data == "START_RECOGNITION":
                print("Starting face recognition thread...")
                loop = asyncio.get_running_loop()
                shutdown_event.clear()
                try:
                    await loop.run_in_executor(None, recognition_thread_worker, loop, websocket, db, 1.2)
                except Exception as e:
                    print(f"Recognition thread error: {e}")
                break
            elif data == "STOP_RECOGNITION":
                print("Stopping face recognition...")
                shutdown_event.set()
                break
            elif data == "RFID_CLIENT_CONNECTED":
                print("RFID client connected successfully!")
                await websocket.send_text("RFID_CLIENT_ACK")
            elif data == "ping":
                # Respond to keepalive ping
                await websocket.send_text("pong")
            elif data == "pong":
                print("Received pong from client")
    except Exception as e:
        print(f"Websocket connection error: {e}")
    finally:
        print("Client disconnected. Cleaning up.")
        shutdown_event.set()
        rfid_websocket_connections.discard(websocket)
        print(f"WebSocket connection removed. Total connections: {len(rfid_websocket_connections)}")

# --- RFID Endpoints ---
# Global RFID scanner instance and WebSocket connections
rfid_scanner_instance = None
rfid_websocket_connections = set()
main_event_loop = None

@app.on_event("startup")
async def startup_event():
    """Capture the main event loop on startup"""
    global main_event_loop
    main_event_loop = asyncio.get_running_loop()
    print(f"Main event loop captured: {main_event_loop}")

@app.get("/rfid/status")
async def get_rfid_status():
    """Get RFID scanner status"""
    try:
        if rfid_scanner_instance and rfid_scanner_instance.is_scanning:
            status = rfid_scanner_instance.get_status()
            return {
                "status": "RFID scanner active",
                "active": True,
                "last_card_uid": status.get("last_card_uid"),
                "reader_connected": status.get("reader_connected")
            }
        else:
            return {"status": "RFID scanner not active", "active": False}
    except Exception as e:
        return {"error": str(e)}

@app.post("/rfid/start")
async def start_rfid_scanner():
    """Start RFID scanner"""
    global rfid_scanner_instance
    try:
        if rfid_scanner_instance and rfid_scanner_instance.is_scanning:
            return {"message": "RFID scanner already running", "success": True}
        
        # Create callback function to broadcast to WebSocket connections
        def on_card_detected(card_uid: str):
            # Broadcast to all WebSocket connections
            print(f"RFID card detected: {card_uid}. Broadcasting to {len(rfid_websocket_connections)} WebSocket connections.")
            
            # Use the stored main event loop to send WebSocket messages
            if main_event_loop and not main_event_loop.is_closed():
                for websocket in rfid_websocket_connections.copy():
                    try:
                        # Schedule the coroutine to run in the main event loop
                        asyncio.run_coroutine_threadsafe(
                            websocket.send_text(f"RFID_DETECTED:{card_uid}"), 
                            main_event_loop
                        )
                        print(f"Sent RFID_DETECTED:{card_uid} to WebSocket")
                    except Exception as e:
                        logger.error(f"Error sending RFID data to WebSocket: {e}")
                        rfid_websocket_connections.discard(websocket)
            else:
                print("Main event loop not available for WebSocket broadcast")
        
        # Create and start RFID scanner
        rfid_scanner_instance = RFIDScanner(on_card_detected=on_card_detected)
        if rfid_scanner_instance.start_scanning():
            return {"message": "RFID scanner started", "success": True}
        else:
            return {"error": "Failed to start RFID scanner", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.post("/rfid/stop")
async def stop_rfid_scanner():
    """Stop RFID scanner"""
    global rfid_scanner_instance
    try:
        if rfid_scanner_instance:
            rfid_scanner_instance.stop_scanning()
            rfid_scanner_instance = None
        return {"message": "RFID scanner stopped", "success": True}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.get("/rfid/detect")
async def detect_rfid_card():
    """Direct RFID card detection endpoint"""
    global rfid_scanner_instance
    try:
        if rfid_scanner_instance and rfid_scanner_instance.is_scanning:
            # Try to read a card directly
            card_uid = rfid_scanner_instance.read_card_uid()
            if card_uid:
                return {
                    "card_detected": True,
                    "card_uid": card_uid,
                    "success": True
                }
            else:
                return {
                    "card_detected": False,
                    "success": True
                }
        else:
            return {"error": "RFID scanner not active", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.get("/users/by-rfid/{rfid_uid}")
async def get_user_by_rfid(rfid_uid: str, db: Session = Depends(get_db)):
    """Get user by RFID UID"""
    try:
        user = db.query(models.User).filter(models.User.rfid_uid == rfid_uid).first()
        
        if not user:
            return {"error": "User not found", "success": False}
        
        user_data = {
            "id_no": user.id_no,
            "full_name": user.full_name,
            "role": user.role.value,
            "department": user.department.name if user.department else "Unknown",
            "folder_name": user.folder_name,
            "image_path": user.image_path,
            "rfid_uid": user.rfid_uid
        }
        
        return {"user": user_data, "success": True}
        
    except Exception as e:
        return {"error": str(e), "success": False}

@app.post("/rebuild_face_database")
async def rebuild_face_database():
    """
    Manual endpoint to force rebuild the face recognition database
    Useful for debugging and ensuring all users are properly loaded
    """
    try:
        print("\n" + "="*60)
        print("MANUAL FACE DATABASE REBUILD REQUESTED")
        print("="*60)
        
        face_system.build_database('database')
        
        # Show what was loaded
        print("\nLoaded Face Embeddings:")
        for name in face_system.known_face_embeddings.keys():
            print(f"  ✓ {name}")
        
        print("="*60 + "\n")
        
        return {
            "success": True,
            "message": "Face database rebuilt successfully",
            "users_loaded": list(face_system.known_face_embeddings.keys()),
            "total_users": len(face_system.known_face_embeddings)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/register_user")
async def register_user(
    full_name: str = Form(...),
    id_no: str = Form(...),
    department: str = Form(...),
    role: str = Form(...),
    rfid_uid: str = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    """
    Register a new user and assign an RFID card UID.
    Now supports image upload for face recognition.
    """
    try:
        # CRITICAL FIX: Strip whitespace from all inputs to prevent mismatch issues
        full_name = full_name.strip()
        id_no = id_no.strip()
        department = department.strip()
        rfid_uid = rfid_uid.strip()
        
        # Check duplicate full_name, id_no, or RFID
        if db.query(models.User).filter(models.User.full_name == full_name).first():
            return {"success": False, "error": "User with this name is already registered"}
        if db.query(models.User).filter(models.User.id_no == id_no).first():
            return {"success": False, "error": "Duplicate ID number"}
        if db.query(models.User).filter(models.User.rfid_uid == rfid_uid).first():
            return {"success": False, "error": "RFID UID already assigned"}
        # Try to find department or create
        dept_obj = db.query(models.Department).filter(models.Department.name == department).first()
        if not dept_obj:
            dept_obj = models.Department(name=department)
            db.add(dept_obj)
            db.commit()
        # Create user folder and save image
        # CRITICAL FIX: Use only the full_name for folder (same as old users)
        # This ensures build_database() can match the folder name to the database full_name
        folder_name = full_name  # Don't add ID - keep it simple like existing users
        os.makedirs(f"database/{folder_name}", exist_ok=True)
        
        # Save user image if provided
        image_path = ""
        static_image_path = ""
        if image and image.filename:
            # Save image as "Full Name.jpg" (not using underscores - match old format)
            image_filename = f"{full_name}.jpg"
            
            # Read the uploaded image
            content = await image.read()
            
            # Save full image to static folder for display
            static_image_path = f"static/images/{image_filename}"
            os.makedirs("static/images", exist_ok=True)
            with open(static_image_path, "wb") as buffer:
                buffer.write(content)
            
            # CRITICAL FIX: Only crop for NEW users with full-body photos
            # Check if image needs cropping (full-body vs face-only)
            db_image_path = f"database/{folder_name}/{image_filename}"
            try:
                from PIL import Image
                import io
                pil_image = Image.open(io.BytesIO(content)).convert('RGB')
                
                # Use YOLO to detect face
                results = face_system.detector(pil_image, imgsz=640, verbose=False)
                
                if len(results[0].boxes) > 0:
                    # Get the first (largest) face
                    detection = results[0].boxes.data[0]
                    x1, y1, x2, y2 = map(int, detection[:4])
                    
                    # Calculate face/image ratio to determine if cropping is needed
                    face_width = x2 - x1
                    face_height = y2 - y1
                    face_area = face_width * face_height
                    image_area = pil_image.width * pil_image.height
                    face_ratio = face_area / image_area
                    
                    print(f"📊 Face occupies {face_ratio:.1%} of image")
                    
                    # Only crop if face is small (< 40% of image = full-body photo)
                    if face_ratio < 0.40:
                        # Add 30% padding around face
                        width, height = pil_image.size
                        padding_x = int((x2 - x1) * 0.3)
                        padding_y = int((y2 - y1) * 0.3)
                        
                        x1 = max(0, x1 - padding_x)
                        y1 = max(0, y1 - padding_y)
                        x2 = min(width, x2 + padding_x)
                        y2 = min(height, y2 + padding_y)
                        
                        # Crop the face region
                        face_crop = pil_image.crop((x1, y1, x2, y2))
                        face_crop.save(db_image_path, 'JPEG', quality=95)
                        print(f"✅ Full-body photo detected - cropped face for better recognition")
                    else:
                        # Face already prominent - save as is
                        with open(db_image_path, "wb") as buffer:
                            buffer.write(content)
                        print(f"✅ Face-only photo detected - saved as is (no cropping needed)")
                else:
                    # No face detected - save full image
                    with open(db_image_path, "wb") as buffer:
                        buffer.write(content)
                    print(f"⚠️ No face detected - saved full image: {db_image_path}")
            except Exception as crop_error:
                # If cropping fails, save full image
                print(f"⚠️ Face cropping failed: {crop_error}. Saving full image.")
                with open(db_image_path, "wb") as buffer:
                    buffer.write(content)
            
            # Store the static path for frontend access (with leading slash)
            image_path = f"/static/images/{image_filename}"
        
        # Create user
        user = models.User(
            full_name=full_name,
            id_no=id_no,
            department_id=dept_obj.id,
            role=models.RoleEnum(role),
            folder_name=folder_name,
            image_path=image_path,
            rfid_uid=rfid_uid,
        )
        db.add(user)
        db.commit()
        
        # Rebuild face recognition database to include new user
        print(f"\n{'='*60}")
        print(f"🔄 REBUILDING FACE DATABASE FOR NEW USER: {full_name}")
        print(f"{'='*60}")
        face_system.build_database('database')
        print(f"\n✅ Face database rebuild complete!")
        print(f"📊 Total users now in system: {len(face_system.known_face_embeddings)}")
        print(f"👥 Users loaded: {list(face_system.known_face_embeddings.keys())}")
        print(f"{'='*60}\n")
        
        return {"success": True, "user": {
            "full_name": user.full_name,
            "id_no": user.id_no,
            "department": department,
            "role": role,
            "rfid_uid": rfid_uid,
            "image_path": image_path,
        }}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}