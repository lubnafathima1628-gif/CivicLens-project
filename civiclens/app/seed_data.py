import os
import datetime
from sqlalchemy.orm import Session
from app.models import User, Incident, Report, AuditLog
from app.duplicate_engine import calculate_civic_score

def seed_database(db: Session):
    """
    Seed database with diverse civic incidents and reports,
    including consolidated duplicate reports to showcase AI consolidation.
    """
    # Check if database is already seeded
    if db.query(Incident).count() > 0:
        return

    print("Seeding initial database with sample civic records...")

    # 1. Create Users
    admin_user = User(
        name="Chief Municipal Officer - Sarah Jenkins",
        email="admin@civiclens.city.gov",
        role="admin",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=30)
    )
    db.add(admin_user)

    citizens = [
        User(name="Alex Rivera", email="alex.rivera@email.com", role="citizen"),
        User(name="Priya Sharma", email="priya.sharma@email.com", role="citizen"),
        User(name="Marcus Chen", email="marcus.chen@email.com", role="citizen"),
        User(name="Emily Davis", email="emily.davis@email.com", role="citizen"),
        User(name="David Miller", email="david.miller@email.com", role="citizen"),
    ]
    for c in citizens:
        db.add(c)
    db.flush()

    # City Base Center Coordinates (e.g., Downtown Civic District)
    # 37.7749, -122.4194 (San Francisco Metro area)

    # 2. Incident 1: Major Road Pothole (With 3 consolidated duplicate reports!)
    inc1 = Incident(
        ticket_number="CVL-2026-1042",
        title="Severe Deep Road Crater & Asphalt Crumbling",
        category="Road Hazard / Pothole",
        department="Department of Public Works",
        status="In Progress",
        base_severity=8,
        report_count=3,
        civic_score=calculate_civic_score(8, 3, "Road Hazard / Pothole"),  # 8*8.5 + 2*7 + 3 = 85.0
        latitude=37.7794,
        longitude=-122.4186,
        address="Market St & 5th St Intersection, Downtown",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=36),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=4)
    )
    db.add(inc1)
    db.flush()

    # Reports for Incident 1 (Consolidated duplicate reports)
    rep1_1 = Report(
        incident_id=inc1.id,
        citizen_name="Alex Rivera",
        citizen_email="alex.rivera@email.com",
        image_url="/static/sample_images/pothole_main_st.jpg",
        description="Deep pothole right after the crosswalk. Cars are swerving abruptly and hitting curbs.",
        ai_detected_category="Road Hazard / Pothole",
        severity_score=8,
        evidence_validity_score=97.4,
        ai_confidence=98.2,
        ai_tags="Road Infrastructure, Traffic Hazard, Vehicle Safety",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Department of Public Works\nASSESSED HAZARD: Level 8/10 (Critical / Urgent)\nSLA: 24 to 48 hours\nEVIDENCE SCORE: 97.4% Authentic Capture",
        latitude=37.7794,
        longitude=-122.4186,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=36)
    )
    rep1_2 = Report(
        incident_id=inc1.id,
        citizen_name="Priya Sharma",
        citizen_email="priya.sharma@email.com",
        image_url="/static/sample_images/pothole_main_st.jpg",
        description="Pothole on 5th & Market popped a cyclist's tire this morning. Very deep and dangerous.",
        ai_detected_category="Road Hazard / Pothole",
        severity_score=8,
        evidence_validity_score=95.8,
        ai_confidence=97.5,
        ai_tags="Road Infrastructure, Cycle Track Hazard",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nDuplicate corroboration verified within 12m radius.",
        latitude=37.7795,
        longitude=-122.4185,
        is_duplicate=True,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=22)
    )
    rep1_3 = Report(
        incident_id=inc1.id,
        citizen_name="David Miller",
        citizen_email="david.miller@email.com",
        image_url="/static/sample_images/pothole_main_st.jpg",
        description="Massive road crater still open in the fast lane, causing long traffic backups.",
        ai_detected_category="Road Hazard / Pothole",
        severity_score=8,
        evidence_validity_score=96.1,
        ai_confidence=98.0,
        ai_tags="Traffic Delay, Asphalt Defect",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nThird corroboration submitted. CivicScore escalated to critical.",
        latitude=37.7793,
        longitude=-122.4187,
        is_duplicate=True,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=6)
    )
    db.add_all([rep1_1, rep1_2, rep1_3])

    db.add(AuditLog(
        incident_id=inc1.id,
        action="CREATED",
        actor="Alex Rivera",
        notes="Incident created via citizen photo. AI Initial Severity: 8/10.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=36)
    ))
    db.add(AuditLog(
        incident_id=inc1.id,
        action="DUPLICATE_LINKED",
        actor="Priya Sharma",
        notes="Duplicate submission consolidated (11.8m away). CivicScore escalated to 78.0.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=22)
    ))
    db.add(AuditLog(
        incident_id=inc1.id,
        action="DUPLICATE_LINKED",
        actor="David Miller",
        notes="Duplicate submission consolidated (14.2m away). CivicScore escalated to 85.0.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=6)
    ))
    db.add(AuditLog(
        incident_id=inc1.id,
        action="WORK_IN_PROGRESS",
        actor="Public Works Dispatch",
        old_value="Assigned",
        new_value="In Progress",
        notes="Asphalt repair crew #3 on site for cold-mix patch remediation.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=4)
    ))

    # 3. Incident 2: Sanitation & Garbage Overflow (With 2 consolidated reports)
    inc2 = Incident(
        ticket_number="CVL-2026-2189",
        title="Commercial Dumpster Overflow & Scatter",
        category="Garbage & Sanitation",
        department="Sanitation & Waste Management",
        status="Verified",
        base_severity=7,
        report_count=2,
        civic_score=calculate_civic_score(7, 2, "Garbage & Sanitation"), # 7*8.5 + 1*7 = 66.5
        latitude=37.7718,
        longitude=-122.4215,
        address="14th St & Mission St, Mission District",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=20),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=8)
    )
    db.add(inc2)
    db.flush()

    rep2_1 = Report(
        incident_id=inc2.id,
        citizen_name="Marcus Chen",
        citizen_email="marcus.chen@email.com",
        image_url="/static/sample_images/garbage_overflow.jpg",
        description="Garbage bin overflowing across sidewalk for past 3 days. Strong odor and rodents visible.",
        ai_detected_category="Garbage & Sanitation",
        severity_score=7,
        evidence_validity_score=94.5,
        ai_confidence=96.0,
        ai_tags="Sanitation, Waste Overflow, Biohazard Risk",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Sanitation & Waste Management\nASSESSED HAZARD: Level 7/10 (High)\nSLA: 12 to 24 hours",
        latitude=37.7718,
        longitude=-122.4215,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=20)
    )
    rep2_2 = Report(
        incident_id=inc2.id,
        citizen_name="Emily Davis",
        citizen_email="emily.davis@email.com",
        image_url="/static/sample_images/garbage_overflow.jpg",
        description="Trash spilled onto pedestrian walkway right outside grocery store.",
        ai_detected_category="Garbage & Sanitation",
        severity_score=7,
        evidence_validity_score=93.2,
        ai_confidence=95.1,
        ai_tags="Public Health, Sidewalk Hazard",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nDuplicate corroboration verified within 18m radius.",
        latitude=37.7719,
        longitude=-122.4214,
        is_duplicate=True,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=8)
    )
    db.add_all([rep2_1, rep2_2])

    db.add(AuditLog(
        incident_id=inc2.id,
        action="CREATED",
        actor="Marcus Chen",
        notes="Incident created via citizen photo. AI Initial Severity: 7/10.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=20)
    ))
    db.add(AuditLog(
        incident_id=inc2.id,
        action="DUPLICATE_LINKED",
        actor="Emily Davis",
        notes="Duplicate submission consolidated (15.5m away). CivicScore escalated to 66.5.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=8)
    ))

    # 4. Incident 3: High Pressure Water Main Burst (Urgent Single Incident)
    inc3 = Incident(
        ticket_number="CVL-2026-3401",
        title="Underground Water Pipeline Rupture & Gushing",
        category="Water & Sewage Leakage",
        department="Water Supply & Sewerage Board",
        status="Assigned",
        base_severity=9,
        report_count=1,
        civic_score=calculate_civic_score(9, 1, "Water & Sewage Leakage"), # 9*8.5 + 5 = 81.5
        latitude=37.7831,
        longitude=-122.4089,
        address="Geary Blvd & Stockton St, Union Square",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=5),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=2)
    )
    db.add(inc3)
    db.flush()

    rep3 = Report(
        incident_id=inc3.id,
        citizen_name="Alex Rivera",
        citizen_email="alex.rivera@email.com",
        image_url="/static/sample_images/water_leak.jpg",
        description="High volume water shooting up from street asphalt. Flooding the whole block and road is sagging.",
        ai_detected_category="Water & Sewage Leakage",
        severity_score=9,
        evidence_validity_score=98.1,
        ai_confidence=99.0,
        ai_tags="Water Conservation, Infrastructure Cave-In Risk, Urgent",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Water Supply & Sewerage Board\nASSESSED HAZARD: Level 9/10 (Critical / Urgent)\nSLA: 6 to 12 hours",
        latitude=37.7831,
        longitude=-122.4089,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=5)
    )
    db.add(rep3)
    db.add(AuditLog(
        incident_id=inc3.id,
        action="ASSIGNED",
        actor="Municipal Dispatch",
        notes="Assigned to Emergency Water Response Unit #1.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(hours=2)
    ))

    # 5. Incident 4: Blocked Storm Drain / Flash Flood Warning
    inc4 = Incident(
        ticket_number="CVL-2026-4552",
        title="Debris Clogged Storm Drain Grate & Water Pooling",
        category="Drainage & Flood Risk",
        department="Stormwater & Drainage Division",
        status="Reported",
        base_severity=8,
        report_count=1,
        civic_score=calculate_civic_score(8, 1, "Drainage & Flood Risk"), # 8*8.5 + 5 = 73.0
        latitude=37.7682,
        longitude=-122.4412,
        address="Haight St & Ashbury St, Upper Haight",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=14),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=14)
    )
    db.add(inc4)
    db.flush()

    rep4 = Report(
        incident_id=inc4.id,
        citizen_name="Priya Sharma",
        citizen_email="priya.sharma@email.com",
        image_url="/static/sample_images/blocked_drainage.jpg",
        description="Storm drain completely choked with branches and plastic. Water rising to sidewalk level.",
        ai_detected_category="Drainage & Flood Risk",
        severity_score=8,
        evidence_validity_score=94.8,
        ai_confidence=97.0,
        ai_tags="Stormwater, Urban Drainage, Flood Risk",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Stormwater & Drainage Division\nASSESSED HAZARD: Level 8/10 (High)\nSLA: 12 to 24 hours",
        latitude=37.7682,
        longitude=-122.4412,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=14)
    )
    db.add(rep4)

    # 6. Incident 5: Broken Streetlight & Dangling Wire
    inc5 = Incident(
        ticket_number="CVL-2026-5813",
        title="Broken Streetlight & Exposed Electrical Wiring",
        category="Streetlight / Electrical",
        department="Municipal Power & Lighting",
        status="Verified",
        base_severity=7,
        report_count=1,
        civic_score=calculate_civic_score(7, 1, "Streetlight / Electrical"), # 7*8.5 = 59.5
        latitude=37.7891,
        longitude=-122.4014,
        address="The Embarcadero & Folsom St, Waterfront",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=40),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=12)
    )
    db.add(inc5)
    db.flush()

    rep5 = Report(
        incident_id=inc5.id,
        citizen_name="Marcus Chen",
        citizen_email="marcus.chen@email.com",
        image_url="/static/sample_images/broken_streetlight.jpg",
        description="Light fixture cracked with exposed wire near pedestrian crosswalk. Very dark at night.",
        ai_detected_category="Streetlight / Electrical",
        severity_score=7,
        evidence_validity_score=96.2,
        ai_confidence=95.5,
        ai_tags="Electrical Hazard, Night Visibility, Public Safety",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Municipal Power & Lighting\nASSESSED HAZARD: Level 7/10 (High)\nSLA: 24 to 48 hours",
        latitude=37.7891,
        longitude=-122.4014,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=40)
    )
    db.add(rep5)

    # 7. Incident 6: Fallen Large Tree Blocking Traffic
    inc6 = Incident(
        ticket_number="CVL-2026-6204",
        title="Fallen Pine Tree Branch Blocking Northbound Lane",
        category="Public Safety / Obstruction",
        department="Parks & Urban Forestry Dept",
        status="In Progress",
        base_severity=8,
        report_count=1,
        civic_score=calculate_civic_score(8, 1, "Public Safety / Obstruction"), # 8*8.5 = 68.0
        latitude=37.7699,
        longitude=-122.4468,
        address="Fell St & Stanyan St, Golden Gate Park Entrance",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=10),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=3)
    )
    db.add(inc6)
    db.flush()

    rep6 = Report(
        incident_id=inc6.id,
        citizen_name="David Miller",
        citizen_email="david.miller@email.com",
        image_url="/static/sample_images/fallen_tree.jpg",
        description="Heavy tree branch fell during morning wind gust, blocking whole left lane.",
        ai_detected_category="Public Safety / Obstruction",
        severity_score=8,
        evidence_validity_score=97.0,
        ai_confidence=98.5,
        ai_tags="Emergency Clearance, Road Obstruction",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Parks & Urban Forestry Dept\nASSESSED HAZARD: Level 8/10 (High)\nSLA: 12 to 24 hours",
        latitude=37.7699,
        longitude=-122.4468,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=10)
    )
    db.add(rep6)

    # 8. Incident 7: Resolved Pothole (To show Resolved status and SLA metrics)
    inc7 = Incident(
        ticket_number="CVL-2026-7095",
        title="Pavement Crack & Pothole Repaired",
        category="Road Hazard / Pothole",
        department="Department of Public Works",
        status="Resolved",
        base_severity=6,
        report_count=1,
        civic_score=calculate_civic_score(6, 1, "Road Hazard / Pothole"),
        latitude=37.7845,
        longitude=-122.4278,
        address="Van Ness Ave & McAllister St, Civic Center",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=3),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(days=1),
        resolved_at=datetime.datetime.utcnow() - datetime.timedelta(days=1)
    )
    db.add(inc7)
    db.flush()

    rep7 = Report(
        incident_id=inc7.id,
        citizen_name="Emily Davis",
        citizen_email="emily.davis@email.com",
        image_url="/static/sample_images/pothole_main_st.jpg",
        description="Medium pothole in middle of lane repaired successfully.",
        ai_detected_category="Road Hazard / Pothole",
        severity_score=6,
        evidence_validity_score=93.5,
        ai_confidence=96.5,
        ai_tags="Road Repair, Completed",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nRemediation confirmed.",
        latitude=37.7845,
        longitude=-122.4278,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(days=3)
    )
    db.add(rep7)
    db.add(AuditLog(
        incident_id=inc7.id,
        action="RESOLVED",
        actor="Public Works Supervisor",
        old_value="In Progress",
        new_value="Resolved",
        notes="Permanent hot-mix asphalt patching completed and verified.",
        timestamp=datetime.datetime.utcnow() - datetime.timedelta(days=1)
    ))

    # 9. Incident 8: Damaged Streetlight Fixture
    inc8 = Incident(
        ticket_number="CVL-2026-8812",
        title="Flickering & Hanging Streetlamp Housing",
        category="Streetlight / Electrical",
        department="Municipal Power & Lighting",
        status="Reported",
        base_severity=5,
        report_count=1,
        civic_score=calculate_civic_score(5, 1, "Streetlight / Electrical"), # 5*8.5 = 42.5
        latitude=37.7599,
        longitude=-122.4148,
        address="24th St & Valencia St, Mission District",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=18),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=18)
    )
    db.add(inc8)
    db.flush()

    rep8 = Report(
        incident_id=inc8.id,
        citizen_name="Alex Rivera",
        citizen_email="alex.rivera@email.com",
        image_url="/static/sample_images/broken_streetlight.jpg",
        description="Streetlamp casing hanging loose over pedestrian walkway.",
        ai_detected_category="Streetlight / Electrical",
        severity_score=5,
        evidence_validity_score=91.8,
        ai_confidence=94.0,
        ai_tags="Lighting, Street Safety",
        ai_summary="[CIVICLENS AI DISPATCH BRIEF]\nTARGET DIVISION: Municipal Power & Lighting\nASSESSED HAZARD: Level 5/10 (Moderate)",
        latitude=37.7599,
        longitude=-122.4148,
        is_duplicate=False,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(hours=18)
    )
    db.add(rep8)

    db.commit()
    print("Database successfully seeded with 8 Incidents and 11 Reports (including 2 duplicate consolidation clusters)!")
