import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.seed_data import seed_database

client = TestClient(app)

def setup_module():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "CivicLens" in response.text
    print("[PASS] test_home_page passed")

def test_report_page():
    response = client.get("/report")
    assert response.status_code == 200
    assert "Submit Verified Civic Incident" in response.text
    print("[PASS] test_report_page passed")

def test_map_page():
    response = client.get("/map")
    assert response.status_code == 200
    assert "civic-map" in response.text
    print("[PASS] test_map_page passed")

def test_admin_page():
    response = client.get("/admin")
    assert response.status_code == 200
    assert "City Problem Intelligence Center" in response.text
    print("[PASS] test_admin_page passed")

def test_track_page():
    response = client.get("/track")
    assert response.status_code == 200
    assert "Track Incident Resolution" in response.text
    print("[PASS] test_track_page passed")

def test_get_incidents_api():
    response = client.get("/api/incidents/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 8
    print(f"[PASS] test_get_incidents_api passed ({len(data)} incidents returned)")

def test_get_kpis_api():
    response = client.get("/api/analytics/kpis")
    assert response.status_code == 200
    data = response.json()
    assert data["total_reports"] >= 10
    assert data["unique_incidents"] >= 8
    assert data["duplicate_reduction_pct"] > 0
    print(f"[PASS] test_get_kpis_api passed (Reports: {data['total_reports']}, Incidents: {data['unique_incidents']}, Duplicate Reduction: {data['duplicate_reduction_pct']}%)")

def test_duplicate_check_api():
    # Coords close to Incident 1 (Market & 5th: 37.7794, -122.4186)
    payload = {
        "latitude": 37.7795,
        "longitude": -122.4185,
        "category": "Road Hazard / Pothole"
    }
    response = client.post("/api/reports/check-duplicate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_duplicate"] is True
    assert data["matching_incident"]["ticket_number"] == "CVL-2026-1042"
    print(f"[PASS] test_duplicate_check_api passed (Matched Ticket: {data['matching_incident']['ticket_number']}, Distance: {data['matching_incident']['distance_meters']}m)")

def test_update_status_api():
    # Update status of Incident 4
    response = client.put("/api/incidents/4/status", json={
        "status": "In Progress",
        "notes": "Crew dispatched to site.",
        "actor": "Admin Test"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "In Progress"
    print("[PASS] test_update_status_api passed")

if __name__ == "__main__":
    setup_module()
    test_home_page()
    test_report_page()
    test_map_page()
    test_admin_page()
    test_track_page()
    test_get_incidents_api()
    test_get_kpis_api()
    test_duplicate_check_api()
    test_update_status_api()
    print("All API integration tests passed successfully!")
