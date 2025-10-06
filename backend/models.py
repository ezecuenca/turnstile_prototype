# We now import Base directly from the database.py file since they are in the same folder.
from database import Base
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLAlchemyEnum, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
import datetime
from enum import Enum


class RoleEnum(Enum):
    student = "student"
    staff = "staff"


class FailureTypeEnum(Enum):
    no_face_detected = "no_face_detected"
    face_mismatch = "face_mismatch"
    id_not_found = "id_not_found"
    multiple_faces = "multiple_faces"
    poor_image_quality = "poor_image_quality"
    system_error = "system_error"
    spoofing_detected = "spoofing_detected"  # Anti-spoofing detection


class User(Base):  # <--- RENAMED from Person to User
    __tablename__ = "users"  # <--- CHANGED from "people" to "users"
    id = Column(Integer, primary_key=True, index=True)
    folder_name = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    id_no = Column(String(50), unique=True, nullable=False)
    role = Column(SQLAlchemyEnum(RoleEnum), nullable=False)
    department_id = Column(Integer, ForeignKey("department.id"), nullable=True)
    image_path = Column(String(255), nullable=False)
    rfid_uid = Column(String(20), unique=True, nullable=True)  # RFID card UID

    department = relationship("Department", backref="users")
    logs = relationship("AttendanceLog", back_populates="user")  # <--- CHANGED from "person" to "user"


class AttendanceLog(Base):
    __tablename__ = "attendance_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # <--- CHANGED from person_id and "people.id"
    log_date = Column(Date, default=datetime.date.today, nullable=False)
    time_in = Column(DateTime, default=datetime.datetime.now, nullable=False)
    time_out = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="logs")

class Admin(Base):
    __tablename__ = 'admins'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)


class FailedScan(Base):
    __tablename__ = 'failed_scans'
    
    id = Column(Integer, primary_key=True, index=True)
    scanned_id = Column(String(50), nullable=True)  # The ID that was scanned (if any)
    failure_type_id = Column(Integer, ForeignKey("failure_types.id"), nullable=False)
    failure_reason = Column(Text, nullable=True)  # Detailed reason for failure
    image_path = Column(String(255), nullable=True)  # Path to captured image (if any)
    timestamp = Column(DateTime, default=datetime.datetime.now, nullable=False)
    
    failure_type_rel = relationship("FailureType", backref="failed_scans")


class Department(Base):
    __tablename__ = 'department'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)


class FailureType(Base):
    __tablename__ = 'failure_types'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)