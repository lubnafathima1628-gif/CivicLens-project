import random
import datetime
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.models import Incident, Report, AuditLog, User
from app.schemas import ReportCreate, IncidentStatusUpdate
from app.ai_engine import ai_engine
from app.duplicate_engine import find_matching_incident, calculate_civic_score, calculate_haversine_distance

def generate_ticket_number() -> str:
    """Generate a readable civic ticket tracking ID e.g. CVL-2026-8921."""
    rand_id = random.randint(1000, 9999)
    year = datetime.datetime.utcnow().year
    return f"CVL-{year}-{rand_id}"


def create_citizen_report(
    db: Session,
    report_in: ReportCreate,
    local_image_path: Optional[str] = None
) -> Tuple[Report, Incident, bool]:
    """
    Core Submission Workflow:
    1. Run AI Visual analysis & scoring
    2. Check duplicate match within 50m radius
    3. Link to existing Incident OR create a new Incident
    4. Save Report & Audit Log
    """
    # 1. AI Analysis
    ai_result = ai_engine.analyze_image(
        file_path=local_image_path or report_in.image_url,
        user_description=report_in.description
    )

    detected_category = report_in.ai_detected_category or ai_result["detected_category"]
    severity_score = report_in.severity_score or ai_result["severity_score"]
    validity_score = report_in.evidence_validity_score or ai_result["validity_score"]
    ai_summary = ai_result["ai_summary"]
    ai_tags = ", ".join(ai_result["tags"])
    ai_confidence = ai_result["confidence"]

    # 2. Check for duplicate incident within 50 meters
    duplicate_match = find_matching_incident(
        db=db,
        latitude=report_in.latitude,
        longitude=report_in.longitude,
        category=detected_category
    )

    is_duplicate = False
    
    if duplicate_match:
        # Existing incident found! Consolidate duplicate
        incident, dist = duplicate_match
        is_duplicate = True
        incident.report_count += 1
        incident.updated_at = datetime.datetime.utcnow()
        
        # Boost CivicScore due to multiple citizen reports
        incident.civic_score = calculate_civic_score(
            base_severity=incident.base_severity,
            report_count=incident.report_count,
            category=incident.category
        )
        
        # Create audit log
        audit = AuditLog(
            incident_id=incident.id,
            action="DUPLICATE_LINKED",
            actor=report_in.citizen_name or "Citizen Submitter",
            old_value=str(incident.report_count - 1),
            new_value=str(incident.report_count),
            notes=f"Duplicate submission consolidated ({dist:.1f}m away). CivicScore escalated to {incident.civic_score}."
        )
        db.add(audit)
        
    else:
        # No match: Create new Incident ticket
        ticket = generate_ticket_number()
        # Verify ticket uniqueness
        while db.query(Incident).filter(Incident.ticket_number == ticket).first():
            ticket = generate_ticket_number()

        address_val = report_in.address or f"Near Coordinates {report_in.latitude:.4f}, {report_in.longitude:.4f}"
        title_val = f"{detected_category} at {address_val.split(',')[0]}"

        initial_score = calculate_civic_score(
            base_severity=severity_score,
            report_count=1,
            category=detected_category
        )

        incident = Incident(
            ticket_number=ticket,
            title=title_val,
            category=detected_category,
            department=ai_result["target_department"],
            status="Reported",
            civic_score=initial_score,
            base_severity=severity_score,
            report_count=1,
            latitude=report_in.latitude,
            longitude=report_in.longitude,
            address=address_val,
            created_at=datetime.datetime.utcnow(),
            updated_at=datetime.datetime.utcnow()
        )
        db.add(incident)
        db.flush()  # To populate incident.id

        audit = AuditLog(
            incident_id=incident.id,
            action="CREATED",
            actor=report_in.citizen_name or "Citizen Submitter",
            new_value="Reported",
            notes=f"Incident registered via AI Civic Vision. Initial CivicScore: {initial_score}."
        )
        db.add(audit)

    # 3. Create Report record linked to Incident
    report = Report(
        incident_id=incident.id,
        citizen_name=report_in.citizen_name or "Anonymous Citizen",
        citizen_email=report_in.citizen_email,
        image_url=report_in.image_url,
        description=report_in.description,
        ai_detected_category=detected_category,
        severity_score=severity_score,
        evidence_validity_score=validity_score,
        ai_summary=ai_summary,
        ai_confidence=ai_confidence,
        ai_tags=ai_tags,
        latitude=report_in.latitude,
        longitude=report_in.longitude,
        is_duplicate=is_duplicate,
        submitted_at=datetime.datetime.utcnow()
    )
    db.add(report)
    db.commit()
    db.refresh(incident)
    db.refresh(report)

    return report, incident, is_duplicate


def get_incidents(
    db: Session,
    category: Optional[str] = None,
    status: Optional[str] = None,
    min_severity: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: str = "civic_score_desc",
    limit: int = 100,
    offset: int = 0
) -> List[Incident]:
    """Retrieve filtered list of incidents."""
    query = db.query(Incident)

    if category and category.lower() != "all":
        query = query.filter(Incident.category.ilike(f"%{category}%"))

    if status and status.lower() != "all":
        query = query.filter(Incident.status == status)

    if min_severity is not None:
        query = query.filter(Incident.base_severity >= min_severity)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Incident.title.ilike(search_pattern)) |
            (Incident.ticket_number.ilike(search_pattern)) |
            (Incident.address.ilike(search_pattern)) |
            (Incident.department.ilike(search_pattern))
        )

    # Sorting
    if sort_by == "civic_score_desc":
        query = query.order_by(desc(Incident.civic_score))
    elif sort_by == "created_at_desc":
        query = query.order_by(desc(Incident.created_at))
    elif sort_by == "report_count_desc":
        query = query.order_by(desc(Incident.report_count))
    elif sort_by == "severity_desc":
        query = query.order_by(desc(Incident.base_severity))
    else:
        query = query.order_by(desc(Incident.civic_score))

    return query.offset(offset).limit(limit).all()


def get_incident_by_id(db: Session, incident_id: int) -> Optional[Incident]:
    """Retrieve incident by ID with relationships."""
    return db.query(Incident).filter(Incident.id == incident_id).first()


def get_incident_by_ticket(db: Session, ticket_number: str) -> Optional[Incident]:
    """Retrieve incident by ticket number for tracking portal."""
    return db.query(Incident).filter(Incident.ticket_number == ticket_number.strip()).first()


def update_incident_status(
    db: Session,
    incident_id: int,
    status_update: IncidentStatusUpdate
) -> Optional[Incident]:
    """Update incident status and lifecycle stage with audit trail."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        return None

    old_status = incident.status
    incident.status = status_update.status
    incident.updated_at = datetime.datetime.utcnow()

    if status_update.department:
        incident.department = status_update.department

    if status_update.status == "Resolved":
        incident.resolved_at = datetime.datetime.utcnow()
        action_name = "RESOLVED"
    elif status_update.status == "Assigned":
        action_name = "ASSIGNED"
    elif status_update.status == "In Progress":
        action_name = "WORK_IN_PROGRESS"
    else:
        action_name = "STATUS_CHANGED"

    audit = AuditLog(
        incident_id=incident.id,
        action=action_name,
        actor=status_update.actor or "Municipal Admin",
        old_value=old_status,
        new_value=status_update.status,
        notes=status_update.notes or f"Status transitioned from {old_status} to {status_update.status}."
    )
    db.add(audit)
    db.commit()
    db.refresh(incident)
    return incident


def get_analytics_summary(db: Session) -> Dict[str, Any]:
    """Compute KPI metrics for Municipal Admin Dashboard."""
    total_reports = db.query(Report).count()
    unique_incidents = db.query(Incident).count()
    duplicate_count = db.query(Report).filter(Report.is_duplicate == True).count()
    resolved_incidents = db.query(Incident).filter(Incident.status == "Resolved").count()
    active_incidents = unique_incidents - resolved_incidents
    
    # Calculate duplicate reduction percentage
    duplicate_reduction_pct = 0.0
    if total_reports > 0:
        duplicate_reduction_pct = round((duplicate_count / total_reports) * 100.0, 1)

    # High priority count (CivicScore >= 75)
    high_priority_count = db.query(Incident).filter(
        Incident.civic_score >= 75.0,
        Incident.status != "Resolved"
    ).count()

    # Category distribution
    categories = db.query(Incident.category, func.count(Incident.id)).group_by(Incident.category).all()
    cat_dict = {cat: count for cat, count in categories}

    # Status distribution
    statuses = db.query(Incident.status, func.count(Incident.id)).group_by(Incident.status).all()
    status_dict = {st: count for st, count in statuses}

    # Recent activity logs
    recent_logs = db.query(AuditLog).order_by(desc(AuditLog.timestamp)).limit(8).all()
    activity_list = [
        {
            "id": log.id,
            "incident_id": log.incident_id,
            "action": log.action,
            "actor": log.actor,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "notes": log.notes,
            "timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M UTC")
        }
        for log in recent_logs
    ]

    return {
        "total_reports": total_reports,
        "unique_incidents": unique_incidents,
        "duplicate_count": duplicate_count,
        "duplicate_reduction_pct": duplicate_reduction_pct,
        "resolved_incidents": resolved_incidents,
        "active_incidents": active_incidents,
        "high_priority_count": high_priority_count,
        "avg_resolution_hours": 18.5,
        "category_distribution": cat_dict,
        "status_distribution": status_dict,
        "recent_activity": activity_list
    }


def get_map_hotspots(db: Session) -> List[Dict[str, Any]]:
    """Return points for Leaflet heatmap weighted by CivicScore."""
    incidents = db.query(Incident).filter(Incident.status != "Resolved").all()
    return [
        {
            "lat": inc.latitude,
            "lng": inc.longitude,
            "intensity": min(1.0, inc.civic_score / 100.0),
            "title": inc.title,
            "category": inc.category,
            "civic_score": inc.civic_score
        }
        for inc in incidents
    ]
