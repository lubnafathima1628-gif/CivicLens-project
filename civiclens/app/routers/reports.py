import os
import uuid
import shutil
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app.models import Report, Incident
from app.schemas import (
    ReportCreate, ReportResponse, AIAnalysisResult,
    DuplicateCheckRequest, DuplicateCheckResponse, MatchingIncidentInfo
)
from app.crud import create_citizen_report
from app.ai_engine import ai_engine
from app.duplicate_engine import find_matching_incident

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.post("/ai-analyze", response_model=AIAnalysisResult)
async def ai_analyze_report(
    image: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None),
    description: Optional[str] = Form(None)
):
    """
    Live AI analysis endpoint:
    Performs visual classification, authenticity validation, severity scoring,
    and municipal brief formulation.
    """
    temp_file_path = None
    
    if image and image.filename:
        # Save temporary upload
        ext = os.path.splitext(image.filename)[1] or ".jpg"
        temp_filename = f"temp_{uuid.uuid4().hex}{ext}"
        temp_file_path = os.path.join(settings.UPLOAD_DIR, temp_filename)
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        target_path = temp_file_path
    elif image_url:
        # Check if local sample image or relative path
        if image_url.startswith("/static/"):
            rel_path = image_url.replace("/static/", "")
            target_path = os.path.join(os.path.dirname(settings.UPLOAD_DIR), rel_path)
        else:
            target_path = image_url
    else:
        # Fallback to sample pothole
        target_path = os.path.join(settings.SAMPLE_DIR, "pothole_main_st.jpg")

    try:
        analysis = ai_engine.analyze_image(file_path=target_path, user_description=description)
        return AIAnalysisResult(
            detected_category=analysis["detected_category"],
            confidence=analysis["confidence"],
            validity_score=analysis["validity_score"],
            severity_score=analysis["severity_score"],
            hazard_level=analysis["hazard_level"],
            recommended_sla=analysis["recommended_sla"],
            target_department=analysis["target_department"],
            tags=analysis["tags"],
            ai_summary=analysis["ai_summary"],
            risk_factors=analysis["risk_factors"]
        )
    finally:
        # Clean up temp file if created
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass


@router.post("/check-duplicate", response_model=DuplicateCheckResponse)
def check_duplicate_incident(
    payload: DuplicateCheckRequest,
    db: Session = Depends(get_db)
):
    """
    Geospatial duplicate detection check within 50m radius.
    """
    match = find_matching_incident(
        db=db,
        latitude=payload.latitude,
        longitude=payload.longitude,
        category=payload.category,
        max_distance_meters=settings.DUPLICATE_RADIUS_METERS
    )

    if match:
        incident, distance = match
        return DuplicateCheckResponse(
            is_duplicate=True,
            matching_incident=MatchingIncidentInfo(
                id=incident.id,
                ticket_number=incident.ticket_number,
                title=incident.title,
                category=incident.category,
                status=incident.status,
                civic_score=incident.civic_score,
                report_count=incident.report_count,
                distance_meters=distance,
                address=incident.address,
                created_at=incident.created_at
            ),
            message=f"Duplicate Match Found: An active {incident.category} incident is already open {distance:.1f} meters away (Ticket: {incident.ticket_number}). Submitting will consolidate your report and escalate priority CivicScore!"
        )
    
    return DuplicateCheckResponse(
        is_duplicate=False,
        matching_incident=None,
        message="No duplicate active incidents found nearby. A new civic ticket will be created."
    )


@router.post("/submit")
async def submit_citizen_report(
    citizen_name: Optional[str] = Form("Anonymous Citizen"),
    citizen_email: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    latitude: float = Form(...),
    longitude: float = Form(...),
    address: Optional[str] = Form(None),
    preset_image_url: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Submit a citizen report with image (uploaded or demo preset),
    runs AI analysis, checks duplicates, and links/creates incident.
    """
    saved_image_url = None
    local_image_path = None

    if image and image.filename:
        # Save file to uploads
        ext = os.path.splitext(image.filename)[1] or ".jpg"
        unique_filename = f"report_{uuid.uuid4().hex[:12]}{ext}"
        save_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        saved_image_url = f"/static/uploads/{unique_filename}"
        local_image_path = save_path
    elif preset_image_url:
        saved_image_url = preset_image_url
        if preset_image_url.startswith("/static/"):
            rel_path = preset_image_url.replace("/static/", "")
            local_image_path = os.path.join(os.path.dirname(settings.UPLOAD_DIR), rel_path)
    else:
        # Default fallback sample
        saved_image_url = "/static/sample_images/pothole_main_st.jpg"
        local_image_path = os.path.join(settings.SAMPLE_DIR, "pothole_main_st.jpg")

    report_in = ReportCreate(
        citizen_name=citizen_name,
        citizen_email=citizen_email,
        image_url=saved_image_url,
        description=description,
        latitude=latitude,
        longitude=longitude,
        address=address
    )

    report, incident, is_duplicate = create_citizen_report(
        db=db,
        report_in=report_in,
        local_image_path=local_image_path
    )

    return {
        "success": True,
        "is_duplicate": is_duplicate,
        "report_id": report.id,
        "incident_id": incident.id,
        "ticket_number": incident.ticket_number,
        "title": incident.title,
        "category": incident.category,
        "department": incident.department,
        "status": incident.status,
        "civic_score": incident.civic_score,
        "total_incident_reports": incident.report_count,
        "severity_score": report.severity_score,
        "validity_score": report.evidence_validity_score,
        "ai_summary": report.ai_summary,
        "message": "Corroborating report consolidated to existing incident!" if is_duplicate else "New Civic incident ticket successfully created!"
    }


@router.get("/", response_model=List[ReportResponse])
def list_reports(
    incident_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List recent citizen reports."""
    query = db.query(Report)
    if incident_id:
        query = query.filter(Report.incident_id == incident_id)
    return query.order_by(Report.submitted_at.desc()).limit(limit).all()


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):
    """Get single report by ID."""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
