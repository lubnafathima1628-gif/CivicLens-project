from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    IncidentResponse, IncidentListResponse, IncidentStatusUpdate
)
from app.crud import (
    get_incidents, get_incident_by_id, get_incident_by_ticket, update_incident_status
)
from app.models import Incident

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])

@router.get("/")
def list_incidents(
    category: Optional[str] = None,
    status: Optional[str] = None,
    min_severity: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: str = Query("civic_score_desc", pattern="^(civic_score_desc|created_at_desc|report_count_desc|severity_desc)$"),
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get filtered & sorted civic incidents list.
    """
    incidents = get_incidents(
        db=db,
        category=category,
        status=status,
        min_severity=min_severity,
        search=search,
        sort_by=sort_by,
        limit=limit,
        offset=offset
    )

    results = []
    for inc in incidents:
        primary_img = inc.reports[0].image_url if inc.reports else "/static/sample_images/pothole_main_st.jpg"
        results.append({
            "id": inc.id,
            "ticket_number": inc.ticket_number,
            "title": inc.title,
            "category": inc.category,
            "department": inc.department,
            "status": inc.status,
            "civic_score": inc.civic_score,
            "base_severity": inc.base_severity,
            "report_count": inc.report_count,
            "latitude": inc.latitude,
            "longitude": inc.longitude,
            "address": inc.address,
            "primary_image_url": primary_img,
            "created_at": inc.created_at.isoformat(),
            "updated_at": inc.updated_at.isoformat()
        })
    return results


@router.get("/ticket/{ticket_number}")
def get_incident_by_ticket_route(ticket_number: str, db: Session = Depends(get_db)):
    """
    Lookup incident by ticket number (e.g. CVL-2026-1042) for citizen tracking.
    """
    incident = get_incident_by_ticket(db, ticket_number)
    if not incident:
        raise HTTPException(status_code=404, detail=f"No civic ticket found with number '{ticket_number}'")
    return incident


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident_details(incident_id: int, db: Session = Depends(get_db)):
    """
    Get comprehensive incident details including consolidated reports and audit logs.
    """
    incident = get_incident_by_id(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.put("/{incident_id}/status", response_model=IncidentResponse)
def update_status(
    incident_id: int,
    status_in: IncidentStatusUpdate,
    db: Session = Depends(get_db)
):
    """
    Update incident lifecycle status: Reported -> Verified -> Assigned -> In Progress -> Resolved.
    """
    valid_statuses = ["Reported", "Verified", "Assigned", "In Progress", "Resolved"]
    if status_in.status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status '{status_in.status}'. Allowed: {', '.join(valid_statuses)}"
        )

    updated_incident = update_incident_status(db, incident_id, status_in)
    if not updated_incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return updated_incident


@router.delete("/{incident_id}")
def delete_incident(incident_id: int, db: Session = Depends(get_db)):
    """Admin cleanup endpoint to remove an incident."""
    incident = get_incident_by_id(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(incident)
    db.commit()
    return {"success": True, "message": f"Incident {incident.ticket_number} deleted"}
