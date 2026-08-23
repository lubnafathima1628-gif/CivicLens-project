import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000"

def test_full_application():
    print("\n--- [1] Testing Web Pages ---")
    pages = [
        ("/", "Landing Page", "CivicLens"),
        ("/report", "Citizen Report Studio", "Submit Verified Civic Incident"),
        ("/map", "Live Incident Map", "civic-map"),
        ("/admin", "Municipal Intelligence Dashboard", "City Problem Intelligence Center"),
        ("/track", "Citizen Ticket Tracker", "Track Incident Resolution"),
    ]
    
    for route, name, expected_text in pages:
        res = requests.get(f"{BASE_URL}{route}")
        assert res.status_code == 200, f"Page {route} returned status {res.status_code}"
        assert expected_text in res.text, f"Expected text '{expected_text}' not in {route}"
        print(f"[OK] {name} ({route}) rendered successfully (HTTP 200)")

    print("\n--- [2] Testing AI Visual Inspection API ---")
    ai_payload = {
        "image_url": "/static/sample_images/water_leak.jpg",
        "description": "Massive high pressure water pipe burst"
    }
    res = requests.post(f"{BASE_URL}/api/reports/ai-analyze", data=ai_payload)
    assert res.status_code == 200, f"AI analyze failed: {res.text}"
    ai_data = res.json()
    assert "Water" in ai_data["detected_category"]
    assert ai_data["confidence"] >= 90.0
    assert ai_data["severity_score"] >= 8
    print(f"[OK] AI Visual Analyzer: Category='{ai_data['detected_category']}', Confidence={ai_data['confidence']}%, Severity={ai_data['severity_score']}/10, Dept='{ai_data['target_department']}'")

    print("\n--- [3] Testing 50m Duplicate Detection Engine ---")
    # Coordinates 14m from Incident 1 (Market St & 5th: 37.7794, -122.4186)
    dupe_payload = {
        "latitude": 37.7795,
        "longitude": -122.4185,
        "category": "Road Hazard / Pothole"
    }
    res = requests.post(f"{BASE_URL}/api/reports/check-duplicate", json=dupe_payload)
    assert res.status_code == 200
    dupe_data = res.json()
    assert dupe_data["is_duplicate"] is True
    matched = dupe_data["matching_incident"]
    print(f"[OK] Duplicate Engine: Matched Ticket '{matched['ticket_number']}' at {matched['distance_meters']}m distance (Report Count: {matched['report_count']})")

    print("\n--- [4] Testing Citizen Report Submission Flow ---")
    # Submit a new unique incident
    report_payload = {
        "citizen_name": "Hackathon Tester",
        "citizen_email": "tester@hackathon.org",
        "description": "Tree branch blocking bike lane on Fell St",
        "latitude": 37.7699,
        "longitude": -122.4468,
        "address": "Fell St & Stanyan St",
        "preset_image_url": "/static/sample_images/fallen_tree.jpg"
    }
    res = requests.post(f"{BASE_URL}/api/reports/submit", data=report_payload)
    assert res.status_code == 200
    sub_data = res.json()
    assert sub_data["success"] is True
    print(f"[OK] Report Submission: Ticket='{sub_data['ticket_number']}', CivicScore={sub_data['civic_score']}, Duplicate={sub_data['is_duplicate']}")

    print("\n--- [5] Testing Municipal Status Lifecycle Manager ---")
    inc_id = sub_data["incident_id"]
    status_payload = {
        "status": "In Progress",
        "department": "Parks & Urban Forestry Dept",
        "notes": "Emergency chainsaw crew dispatched to site.",
        "actor": "Municipal Dispatcher Chief"
    }
    res = requests.put(f"{BASE_URL}/api/incidents/{inc_id}/status", json=status_payload)
    assert res.status_code == 200
    updated_inc = res.json()
    assert updated_inc["status"] == "In Progress"
    print(f"[OK] Incident Lifecycle: Updated Ticket '{updated_inc['ticket_number']}' to status '{updated_inc['status']}'")

    print("\n--- [6] Testing Analytics & KPI Calculations ---")
    res = requests.get(f"{BASE_URL}/api/analytics/kpis")
    assert res.status_code == 200
    kpis = res.json()
    assert kpis["total_reports"] >= 10
    assert kpis["duplicate_reduction_pct"] > 0
    print(f"[OK] Municipal KPIs: Total Reports={kpis['total_reports']}, Unique Incidents={kpis['unique_incidents']}, Duplicate Reduction={kpis['duplicate_reduction_pct']}%, Hotspots={kpis['high_priority_count']}")

    print("\n--- [7] Testing CSV & JSON Data Exports ---")
    csv_res = requests.get(f"{BASE_URL}/api/analytics/export/csv")
    assert csv_res.status_code == 200
    assert "Ticket Number,Title,Category" in csv_res.text
    print(f"[OK] CSV Export: {len(csv_res.text.splitlines())} lines generated")

    json_res = requests.get(f"{BASE_URL}/api/analytics/export/json")
    assert json_res.status_code == 200
    export_json = json_res.json()
    assert isinstance(export_json, list)
    print(f"[OK] JSON Export: {len(export_json)} records exported")

    print("\n=======================================================")
    print("  ALL CIVICLENS E2E INTEGRATION TESTS PASSED 100%!")
    print("=======================================================\n")

if __name__ == "__main__":
    test_full_application()
