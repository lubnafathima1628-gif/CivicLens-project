import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

# User Schemas
class UserBase(BaseModel):
    name: str
    email: str
    role: str = "citizen"

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# AI Engine Schemas
class AIAnalysisResult(BaseModel):
    detected_category: str
    confidence: float
    validity_score: float
    severity_score: int
    hazard_level: str
    recommended_sla: str
    target_department: str
    tags: List[str]
    ai_summary: str
    risk_factors: List[str]


# Duplicate Check Schemas
class DuplicateCheckRequest(BaseModel):
    latitude: float
    longitude: float
    category: Optional[str] = None

class MatchingIncidentInfo(BaseModel):
    id: int
    ticket_number: str
    title: str
    category: str
    status: str
    civic_score: float
    report_count: int
    distance_meters: float
    address: str
    created_at: datetime.datetime

class DuplicateCheckResponse(BaseModel):
    is_duplicate: bool
    matching_incident: Optional[MatchingIncidentInfo] = None
    message: str


# Report Schemas
class ReportCreate(BaseModel):
    citizen_name: Optional[str] = "Anonymous Citizen"
    citizen_email: Optional[str] = None
    image_url: str
    description: Optional[str] = None
    ai_detected_category: Optional[str] = None
    severity_score: Optional[int] = None
    evidence_validity_score: Optional[float] = None
    latitude: float
    longitude: float
    address: Optional[str] = None


class ReportResponse(BaseModel):
    id: int
    incident_id: int
    user_id: Optional[int]
    citizen_name: str
    citizen_email: Optional[str]
    image_url: str
    description: Optional[str]
    ai_detected_category: str
    severity_score: int
    evidence_validity_score: float
    ai_summary: Optional[str]
    ai_confidence: Optional[float]
    ai_tags: Optional[str]
    latitude: float
    longitude: float
    is_duplicate: bool
    submitted_at: datetime.datetime

    class Config:
        from_attributes = True


# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: int
    incident_id: int
    action: str
    actor: str
    old_value: Optional[str]
    new_value: Optional[str]
    notes: Optional[str]
    timestamp: datetime.datetime

    class Config:
        from_attributes = True


# Incident Schemas
class IncidentStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None
    department: Optional[str] = None
    actor: Optional[str] = "Municipal Admin"


class IncidentResponse(BaseModel):
    id: int
    ticket_number: str
    title: str
    category: str
    department: str
    status: str
    civic_score: float
    base_severity: int
    report_count: int
    latitude: float
    longitude: float
    address: str
    created_at: datetime.datetime
    updated_at: datetime.datetime
    resolved_at: Optional[datetime.datetime]
    reports: List[ReportResponse] = []
    audit_logs: List[AuditLogResponse] = []

    class Config:
        from_attributes = True


class IncidentListResponse(BaseModel):
    id: int
    ticket_number: str
    title: str
    category: str
    department: str
    status: str
    civic_score: float
    base_severity: int
    report_count: int
    latitude: float
    longitude: float
    address: str
    primary_image_url: Optional[str] = None
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True


# Analytics Schemas
class AnalyticsSummary(BaseModel):
    total_reports: int
    unique_incidents: int
    duplicate_count: int
    duplicate_reduction_pct: float
    resolved_incidents: int
    active_incidents: int
    high_priority_count: int
    avg_resolution_hours: float
    category_distribution: dict
    status_distribution: dict
    recent_activity: List[dict]
