import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ai_engine import ai_engine

def test_ai_classification_pothole():
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "sample_images", "pothole_main_st.jpg")
    result = ai_engine.analyze_image(file_path=sample_path, user_description="Deep crater on asphalt")
    
    assert "Road Hazard" in result["detected_category"] or "Pothole" in result["detected_category"]
    assert result["confidence"] >= 80.0
    assert result["validity_score"] >= 80.0
    assert 1 <= result["severity_score"] <= 10
    assert result["target_department"] == "Department of Public Works"
    assert "CIVICLENS AI DISPATCH BRIEF" in result["ai_summary"]
    print("[PASS] test_ai_classification_pothole passed")

def test_ai_classification_water():
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "sample_images", "water_leak.jpg")
    result = ai_engine.analyze_image(file_path=sample_path, user_description="Water pipe burst gushing")
    
    assert "Water" in result["detected_category"]
    assert result["severity_score"] >= 7
    assert result["target_department"] == "Water Supply & Sewerage Board"
    print("[PASS] test_ai_classification_water passed")

def test_ai_classification_garbage():
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "sample_images", "garbage_overflow.jpg")
    result = ai_engine.analyze_image(file_path=sample_path, user_description="Garbage dumpster overflow")
    
    assert "Garbage" in result["detected_category"] or "Sanitation" in result["detected_category"]
    print("[PASS] test_ai_classification_garbage passed")

if __name__ == "__main__":
    test_ai_classification_pothole()
    test_ai_classification_water()
    test_ai_classification_garbage()
    print("All AI Engine unit tests passed successfully!")
