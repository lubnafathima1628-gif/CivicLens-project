import datetime
from sqlalchemy import Column, Integer, Float, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    role = Column(String(50), default="citizen")  # citizen, admin, officer
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    reports = relationship("Report", back_populates="user")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    ticket_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False, index=True)  # Road Damage, Sanitation, Streetlight, Water Leak, Drainage, Safety
    department = Column(String(150), default="Public Works Department")
    status = Column(String(50), default="Reported", index=True)  # Reported, Verified, Assigned, In Progress, Resolved
    
    # Priority & Severity
    civic_score = Column(Float, default=50.0, index=True)  # Computed 1-100 score
    base_severity = Column(Integer, default=5)            # 1 - 10
    report_count = Column(Integer, default=1)             # Total citizen reports grouped
    
    # Geospatial
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String(255), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    reports = relationship("Report", back_populates="incident", cascade="all, delete-orphan", order_by="desc(Report.submitted_at)")
    audit_logs = relationship("AuditLog", back_populates="incident", cascade="all, delete-orphan", order_by="desc(AuditLog.timestamp)")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    citizen_name = Column(String(100), default="Anonymous Citizen")
    citizen_email = Column(String(150), nullable=True)
    
    # Content & Media
    image_url = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    
    # AI Engine Outputs
    ai_detected_category = Column(String(100), nullable=False)
    severity_score = Column(Integer, default=5)              # 1 - 10
    evidence_validity_score = Column(Float, default=90.0)    # 0 - 100%
    ai_summary = Column(Text, nullable=True)                 # Formatted municipal summary
    ai_confidence = Column(Float, default=95.0)              # Detection confidence %
    ai_tags = Column(String(255), nullable=True)             # Comma-separated tags
    
    # Geospatial
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Duplicate Status
    is_duplicate = Column(Boolean, default=False)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    incident = relationship("Incident", back_populates="reports")
    user = relationship("User", back_populates="reports")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    action = Column(String(100), nullable=False)  # CREATED, DUPLICATE_LINKED, STATUS_CHANGED, ASSIGNED, RESOLVED
    actor = Column(String(100), default="System")
    old_value = Column(String(100), nullable=True)
    new_value = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    incident = relationship("Incident", back_populates="audit_logs")
