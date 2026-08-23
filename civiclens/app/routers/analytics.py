import io
import csv
import json
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud import get_analytics_summary, get_map_hotspots
from app.models import Incident

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    """
    Fetch municipal intelligence dashboard KPIs and breakdown data.
    """
    return get_analytics_summary(db)


@router.get("/hotspots")
def get_hotspots(db: Session = Depends(get_db)):
    """
    Fetch high-priority geospatial incident coordinates for Leaflet Heatmap layer.
    """
    return get_map_hotspots(db)


@router.get("/export/csv")
def export_incidents_csv(db: Session = Depends(get_db)):
    """
    Export all civic incidents to CSV format for municipal data reporting.
    """
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow([
        "Ticket Number", "Title", "Category", "Department", "Status",
        "CivicScore", "Severity (1-10)", "Report Count", "Latitude", "Longitude",
        "Address", "Created At", "Updated At", "Resolved At"
    ])
    
    for inc in incidents:
        writer.writerow([
            inc.ticket_number,
            inc.title,
            inc.category,
            inc.department,
            inc.status,
            inc.civic_score,
            inc.base_severity,
            inc.report_count,
            inc.latitude,
            inc.longitude,
            inc.address,
            inc.created_at.isoformat() if inc.created_at else "",
            inc.updated_at.isoformat() if inc.updated_at else "",
            inc.resolved_at.isoformat() if inc.resolved_at else ""
        ])
        
    output.seek(0)
    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=civiclens_incidents_export.csv"
    return response


@router.get("/export/json")
def export_incidents_json(db: Session = Depends(get_db)):
    """
    Export all civic incidents to formatted JSON.
    """
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).all()
    data = []
    for inc in incidents:
        data.append({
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
            "created_at": inc.created_at.isoformat() if inc.created_at else None,
            "updated_at": inc.updated_at.isoformat() if inc.updated_at else None,
            "resolved_at": inc.resolved_at.isoformat() if inc.resolved_at else None
        })
    
    response = Response(content=json.dumps(data, indent=2), media_type="application/json")
    response.headers["Content-Disposition"] = "attachment; filename=civiclens_incidents_export.json"
    return response
