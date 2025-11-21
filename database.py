import os
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from dotenv import load_dotenv
import enum

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is required. Please configure your database connection.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class UserRole(enum.Enum):
    PATIENT = "patient"
    CLINICIAN = "clinician"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(Enum(UserRole), default=UserRole.PATIENT, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    assessments = relationship("Assessment", back_populates="user", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
    appointments = relationship("Appointment", foreign_keys="Appointment.patient_id", back_populates="patient")

class Assessment(Base):
    __tablename__ = "assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    phq9_responses = Column(JSON, nullable=False)
    phq9_score = Column(Integer, nullable=False)
    phq9_severity = Column(String, nullable=False)
    
    gad7_responses = Column(JSON, nullable=False)
    gad7_score = Column(Integer, nullable=False)
    gad7_severity = Column(String, nullable=False)
    
    combined_risk_level = Column(String, nullable=False)
    triage_category = Column(String, nullable=False)
    triage_timeline = Column(String, nullable=False)
    
    suicide_risk_detected = Column(Boolean, default=False)
    crisis_intervention_provided = Column(Boolean, default=False)
    
    coping_strategies = Column(JSON)
    clinician_notes = Column(Text)
    reviewed_by_clinician = Column(Boolean, default=False)
    reviewed_at = Column(DateTime)
    reviewed_by_user_id = Column(Integer, ForeignKey("users.id"))
    
    user = relationship("User", back_populates="assessments", foreign_keys=[user_id])
    chat_session = relationship("ChatSession", back_populates="assessment", uselist=False)

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = Column(JSON, nullable=False, default=list)
    crisis_detected = Column(Boolean, default=False)
    crisis_timestamp = Column(DateTime)
    
    user = relationship("User", back_populates="chat_sessions")
    assessment = relationship("Assessment", back_populates="chat_session")

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    clinician_id = Column(Integer, ForeignKey("users.id"))
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    
    scheduled_at = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Integer, default=60)
    status = Column(String, default="scheduled")
    appointment_type = Column(String)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    patient = relationship("User", foreign_keys=[patient_id], back_populates="appointments")

def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        return db
    finally:
        pass

def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)

def close_db(db: Session):
    """Close database session."""
    db.close()
