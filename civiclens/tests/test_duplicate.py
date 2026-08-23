import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.duplicate_engine import calculate_haversine_distance, calculate_civic_score

def test_haversine_distance_calculation():
    # Coords roughly 15 meters apart
    lat1, lon1 = 37.7794, -122.4186
    lat2, lon2 = 37.7795, -122.4185
    
    dist = calculate_haversine_distance(lat1, lon1, lat2, lon2)
    assert 10.0 <= dist <= 20.0, f"Expected ~15m, got {dist}"
    print(f"[PASS] test_haversine_distance_calculation passed (distance: {dist:.1f}m)")

def test_haversine_distance_far():
    # Coords ~1 km apart
    lat1, lon1 = 37.7749, -122.4194
    lat2, lon2 = 37.7849, -122.4194
    
    dist = calculate_haversine_distance(lat1, lon1, lat2, lon2)
    assert dist > 1000.0, f"Expected > 1000m, got {dist}"
    print(f"[PASS] test_haversine_distance_far passed (distance: {dist:.1f}m)")

def test_civic_score_boost_escalation():
    # 1 report with base severity 8
    score_1 = calculate_civic_score(base_severity=8, report_count=1, category="Road Hazard / Pothole")
    # 3 duplicate reports consolidated
    score_3 = calculate_civic_score(base_severity=8, report_count=3, category="Road Hazard / Pothole")
    
    assert score_3 > score_1, "CivicScore should escalate with multiple corroborations"
    assert score_1 == 71.0
    assert score_3 == 85.0
    print(f"[PASS] test_civic_score_boost_escalation passed (Single: {score_1} -> 3 Corroborations: {score_3})")

if __name__ == "__main__":
    test_haversine_distance_calculation()
    test_haversine_distance_far()
    test_civic_score_boost_escalation()
    print("All Duplicate Engine unit tests passed successfully!")
